#include "GoblinDen.h"

#include "Components/StaticMeshComponent.h"
#include "HAL/PlatformProcess.h"
#include "Misc/Paths.h"

namespace
{
    using CreateFn = void* (*)(float);
    using AddFn = int (*)(void*, float, float, float, float, float, float, float, float, float);
    using StepFn = void (*)(void*, float);
    using PoseFn = void (*)(void*, int, float*);
    using DestroyFn = void (*)(void*);

    void* Library = nullptr;
    CreateFn DropCreate = nullptr;
    AddFn DropAdd = nullptr;
    StepFn DropStep = nullptr;
    PoseFn DropPose = nullptr;
    DestroyFn DropDestroy = nullptr;

    bool LoadDrop()
    {
        if (Library) return DropCreate != nullptr;
        const FString Path = FPaths::Combine(FPaths::ProjectDir(), TEXT("Binaries/Win64/jolt_drop.dll"));
        Library = FPlatformProcess::GetDllHandle(*Path);
        if (!Library)
        {
            UE_LOG(LogTemp, Warning, TEXT("Jolt drop DLL missing at %s"), *Path);
            return false;
        }
        UE_LOG(LogTemp, Display, TEXT("Jolt drop DLL loaded"));
        DropCreate = reinterpret_cast<CreateFn>(FPlatformProcess::GetDllExport(Library, TEXT("drop_create")));
        DropAdd = reinterpret_cast<AddFn>(FPlatformProcess::GetDllExport(Library, TEXT("drop_add")));
        DropStep = reinterpret_cast<StepFn>(FPlatformProcess::GetDllExport(Library, TEXT("drop_step")));
        DropPose = reinterpret_cast<PoseFn>(FPlatformProcess::GetDllExport(Library, TEXT("drop_pose")));
        DropDestroy = reinterpret_cast<DestroyFn>(FPlatformProcess::GetDllExport(Library, TEXT("drop_destroy")));
        return DropCreate && DropAdd && DropStep && DropPose && DropDestroy;
    }
}

void AGoblinDenMode::ResetFalls()
{
    if (DropWorld && DropDestroy) DropDestroy(DropWorld);
    DropWorld = nullptr;
    Falls.Reset();
}

void AGoblinDenMode::StartCollapse(FDenNest& Nest)
{
    Nest.Falling = true;
    Nest.FallTime = 0;
    if (!DropWorld && LoadDrop()) DropWorld = DropCreate(0.f);
    TArray<UStaticMeshComponent*> Parts = Nest.Ribs;
    if (Nest.Heart)
    {
        TInlineComponentArray<UStaticMeshComponent*> Shells(Nest.Actor);
        for(auto* Shell:Shells) if(!Nest.Ribs.Contains(Shell)) Shell->SetVisibility(false);
        Piece(Nest.Actor,TEXT("ShaleFall"),NAME_None,Nest.Center,FVector(180),FRotator::ZeroRotator,false);
        // Keep the collapsed shell low and dark so only live nests glow.
        for(int I=0;I<5;++I)
        {
            const FVector Ray=FVector::ForwardVector.RotateAngleAxis(72*I,FVector::UpVector);
            Piece(Nest.Actor,TEXT("ImpactChip"),TEXT("Ash"),Nest.Center+Ray*49+FVector(0,0,9),
                FVector(56,39,18),Ray.Rotation(),false);
        }
        Burst(Nest.Center+FVector(0,0,44),TEXT("Spark"),9,165);
    }
    for (UStaticMeshComponent* Mesh : Parts)
    {
        if (!Mesh) continue;
        FFallPiece Piece;
        Piece.Mesh = Mesh;
        Piece.Origin = Mesh->GetComponentLocation();
        Piece.Rot = Mesh->GetComponentQuat();
        const FVector Away = (Piece.Origin - Nest.Center).GetSafeNormal2D();
        Piece.Velocity = Away * 160.f + FVector(0, 0, 240.f);
        if (DropWorld)
        {
            const float Jx = Piece.Origin.X * .01f;
            const float Jy = Piece.Origin.Z * .01f;
            const float Jz = Piece.Origin.Y * .01f;
            Piece.Id = DropAdd(DropWorld, Jx, Jy, Jz, .42f, .28f, .55f,
                Away.X * 1.4f, 2.1f, Away.Y * 1.4f);
        }
        for(int Slot=0;Slot<Mesh->GetNumMaterials();++Slot) Mesh->SetMaterial(Slot,Surfaces.FindRef(TEXT("Ash")));
        Mesh->SetMobility(EComponentMobility::Movable);
        Falls.Add(Piece);
    }
}

void AGoblinDenMode::StepFalls(float Delta)
{
    if (Falls.Num() == 0) return;
    Delta = FMath::Clamp(Delta, 0.f, .05f);
    if (DropWorld && DropStep) DropStep(DropWorld, Delta);
    for (FFallPiece& Piece : Falls)
    {
        if (!Piece.Mesh) continue;
        if (DropWorld && Piece.Id >= 0 && DropPose)
        {
            float Pose[7] = {};
            DropPose(DropWorld, Piece.Id, Pose);
            const FVector Now(Pose[0] * 100.f, Pose[2] * 100.f, Pose[1] * 100.f);
            const FQuat Tumble(Pose[3], Pose[5], Pose[4], Pose[6]);
            Piece.Mesh->SetWorldLocation(Now);
            Piece.Mesh->SetWorldRotation(Tumble * Piece.Rot);
            continue;
        }
        Piece.Velocity.Z -= 980.f * Delta;
        Piece.Origin += Piece.Velocity * Delta;
        if (Piece.Origin.Z < 6.f)
        {
            Piece.Origin.Z = 6.f;
            Piece.Velocity.Z *= -.18f;
            Piece.Velocity.X *= .55f;
            Piece.Velocity.Y *= .55f;
        }
        Piece.Rot = FQuat(FVector(Piece.Velocity.Y, -Piece.Velocity.X, 40.f).GetSafeNormal(), Delta * 2.4f) * Piece.Rot;
        Piece.Mesh->SetWorldLocation(Piece.Origin);
        Piece.Mesh->SetWorldRotation(Piece.Rot);
    }
    for (FDenNest& Nest : Nests)
        if (Nest.Falling && (Nest.FallTime+=Delta)>1.8f)
        {
            Nest.Falling=false;
            Falls.RemoveAll([&](const FFallPiece& Part){return Part.Mesh && Part.Mesh->GetOwner()==Nest.Actor;});
        }
}
