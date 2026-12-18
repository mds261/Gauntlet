// Included inside AGoblinDenMode::PlayReel so the trailer reuses its combat brain (FightNow, MoveHero, Swing, Dodge).
// -Trailer -benchmark -fps=30: one PNG per simulated frame in Saved/Trailer/frames, plus TRAILERSCENE / TRAILERSFX
// log lines that Tools/Trailer/edit.py turns into cuts, titles and the soundtrack. Never writes the save.
if (Trailer)
{
    // Offset from a smoothed focus point, and field of view, eased from start to end of the scene.
    struct FScene { const TCHAR* Name; float Seconds; int32 Floor; int32 Champion; FVector From, To; float FovFrom, FovTo; };
    static const FScene Scenes[] = {
        {TEXT("hall"),    4.5f, -1, 0, {0,1900,1520}, {0,1280,900},  47, 42},
        {TEXT("abbey"),   6.0f,  0, 1, {-900,1500,2300}, {0,900,900}, 62, 52},
        {TEXT("move"),    6.5f,  0, 1, {-260,820,700}, {340,760,620}, 50, 50},
        {TEXT("knight"),  8.0f,  0, 0, {480,850,850}, {-420,760,800}, 50, 46},
        {TEXT("blade"),   7.5f,  0, 1, {-500,800,820}, {380,700,760}, 50, 46},
        {TEXT("archer"),  7.5f,  7, 2, {420,900,920}, {-300,850,860}, 52, 50},
        {TEXT("mage"),    7.5f, 13, 3, {-420,920,940}, {300,860,880}, 52, 50},
        {TEXT("nest"),    3.4f,  0, 0, {300,760,760}, {-200,700,700}, 48, 44},
        {TEXT("treasure"),5.5f,  0, 1, {0,1350,1500}, {0,820,860}, 52, 46},
        {TEXT("boss"),    9.0f, 14, 0, {0,1050,1050}, {420,820,720}, 55, 48},
        {TEXT("outro"),   5.0f,  0, 0, {0,700,620}, {0,1500,1900}, 46, 62},
    };
    static int32 Scene = -1;
    static int32 Beat = 0;
    static FVector Focus = FVector::ZeroVector;
    static int32 TargetNest = INDEX_NONE;

    const auto Put = [&](FVector At, FVector Toward)
    {
        HeroPosition = At;
        Facing = Toward.GetSafeNormal2D();
        if (Facing.IsNearlyZero()) Facing = FVector(1, 0, 0);
        RunDir = Facing;
        Hero.MoveVelocity = FVector::ZeroVector;
        if (Hero.Actor) Hero.Actor->SetActorLocationAndRotation(HeroPosition, Facing.Rotation());
        if (GearActor) GearActor->SetActorLocationAndRotation(HeroPosition, Facing.Rotation());
    };
    // A ring of raiders on open ground around the hero.
    const auto Horde = [&](int32 Count, float Near)
    {
        int32 Made = 0;
        for (int32 I = 0; I < Count * 6 && Made < Count; ++I)
        {
            const FVector Dir = FVector::ForwardVector.RotateAngleAxis(I * 67.f, FVector::UpVector);
            const FVector At = HeroPosition + Dir * (Near + (I % 5) * 95.f);
            if (!CanStand(At, 50)) continue;
            AddEnemy(Made % 7 == 6 ? 2 : Made % 4 == 3 ? 1 : 0, At);
            Foes.Last().Alert = true;
            Foes.Last().Recovery = .3f + (Made % 4) * .18f;
            ++Made;
        }
    };
    // The widest clear floor, so long-range spells have somewhere to fly.
    const auto OpenGround = [&]()
    {
        FVector Best = HeroPosition;
        int32 BestScore = -1;
        for (int32 Y = 4; Y < Layout->Height - 4; Y += 2)
            for (int32 X = 4; X < Layout->Width - 4; X += 2)
            {
                const FVector At = Center(FIntPoint(X, Y));
                if (!CanStand(At, 50)) continue;
                int32 Score = 0;
                for (int32 J = -2; J <= 2; ++J)
                    for (int32 I = -2; I <= 3; ++I)
                        if (CanStand(At + FVector(I * 300.f, J * 300.f, 0), 90)) ++Score;
                if (Score > BestScore) { BestScore = Score; Best = At; }
            }
        return Best;
    };
    const auto OpenScene = [&](int32 Index)
    {
        Scene = Index;
        const FScene& S = Scenes[Index];
        Beat = 0;
        ClassIndex = S.Champion;
        Relics = 0;
        QuietCamera = true;
        FMath::RandInit(4100 + Index);
        if (S.Floor < 0) LoadStage(0, false, true);
        else
        {
            Checkpoints[S.Floor / 5] = S.Floor % 5;
            LoadStage(S.Floor / 5, false, false);
        }
        Open(Index);
        const auto Cell = [&](int32 X, int32 Y) { return Center(FIntPoint(X, Y)); };
        const FString Name = S.Name;
        if (Name == TEXT("hall")) { Focus = FVector(0, 0, 94); }
        else
        {
            if (Name == TEXT("abbey")) Put(Cell(9, 30), FVector(1, 0, 0));
            else if (Name == TEXT("move")) Put(Cell(36, 30), FVector(1, 0, 0));
            else if (Name == TEXT("knight")) { Put(Cell(26, 32), FVector(0, -1, 0)); Horde(14, 330); }
            else if (Name == TEXT("blade")) { Put(Cell(40, 10), FVector(1, 0, 0)); Horde(14, 320); }
            else if (Name == TEXT("archer")) { Put(Center(Layout->Rooms[1]), FVector(1, 0, 0)); Horde(13, 520); }
            else if (Name == TEXT("mage"))
            {
                Put(OpenGround(), FVector(1, 0, 0));
                // A fan of raiders ahead, so every bolt crosses the screen.
                int32 Made = 0;
                for (int32 I = 0; I < 90 && Made < 15; ++I)
                {
                    const FVector Dir = FVector::ForwardVector.RotateAngleAxis(((I * 29) % 90) - 45.f, FVector::UpVector);
                    const FVector At = HeroPosition + Dir * (520.f + (I % 6) * 90.f);
                    if (!CanStand(At, 50)) continue;
                    AddEnemy(Made % 7 == 6 ? 2 : Made % 4 == 3 ? 1 : 0, At);
                    Foes.Last().Alert = true;
                    Foes.Last().Recovery = .5f + (Made % 4) * .2f;
                    ++Made;
                }
            }
            else if (Name == TEXT("nest"))
            {
                // Stand beside a nest (screen left or right of it) so both stay in frame.
                Put(Cell(30, 37), FVector(1, 0, 0));
                TargetNest = INDEX_NONE;
                for (int32 I = 0; I < Nests.Num() && TargetNest == INDEX_NONE; ++I)
                    for (const float Side : {-1.f, 1.f})
                    {
                        const FVector At = Nests[I].Center + FVector(Side * 430.f, 40, 0);
                        if (!CanStand(At, 46) || !CanStand(Nests[I].Center + FVector(Side * 230.f, 40, 0), 46)) continue;
                        Put(At, FVector(-Side, 0, 0));
                        TargetNest = I;
                        Nests[I].Health = FMath::Min(Nests[I].Health, 110.f);
                        break;
                    }
            }
            else if (Name == TEXT("treasure"))
            {
                Put(Cell(43, 50), FVector(1, 0, 0));
                for (int32 I = 0; I < Finds.Num(); ++I)
                    if (Finds[I].Kind == EFindKind::Wall) { ClaimFind(I); break; }
            }
            else if (Name == TEXT("boss"))
            {
                GateOpen = true;
                for (FDenFoe& Foe : Foes)
                    if (Foe.Type == 3 && Foe.Health > 0)
                    {
                        Foe.Alert = true;
                        for (int32 I = 0; I < 8; ++I)
                        {
                            const FVector Dir = FVector(-1, 0, 0).RotateAngleAxis(I * 45.f, FVector::UpVector);
                            if (CanStand(Foe.Position + Dir * 520.f, 46)) { Put(Foe.Position + Dir * 520.f, -Dir); break; }
                        }
                        break;
                    }
                Horde(6, 420);
            }
            else if (Name == TEXT("outro")) Put(Cell(26, 35), FVector(0, 1, 0));
            Focus = HeroPosition;
            if (Name == TEXT("mage")) Focus += FVector(260, 0, 0);
            if (Name == TEXT("nest") && Nests.IsValidIndex(TargetNest)) Focus = (HeroPosition + Nests[TargetNest].Center) * .5f;
        }
        UpdateCamera(0, true);
        UE_LOG(LogTemp, Display, TEXT("TRAILERSCENE %s %d"), S.Name, TrailerFrame);
    };

    if (Scene < 0) OpenScene(0);
    else if (Beat >= FMath::RoundToInt(Scenes[Scene].Seconds * 30.f))
    {
        if (Scene + 1 >= UE_ARRAY_COUNT(Scenes))
        {
            UE_LOG(LogTemp, Display, TEXT("TRAILEREND %d"), TrailerFrame);
            FPlatformMisc::RequestExit(false);
            return;
        }
        OpenScene(Scene + 1);
    }
    const FScene& S = Scenes[Scene];
    const FString Name = S.Name;
    T += Delta;
    ++Beat;
    Invulnerable = FMath::Max(Invulnerable, .2f);
    Health = MaxHealth;
    Shake = FMath::Min(Shake, 14.f);
    for (FDenFoe& Foe : Foes)
        if (Foe.Type == 3 && Foe.Health > 0) Foe.Health = FMath::Max(Foe.Health, Foe.Maximum * .45f); // no floor change mid-shot
    Fury = T < 4.4f ? FMath::Min(Fury, 60.f) : (!UsedFury ? 100.f : Fury);

    const auto Cell = [&](int32 X, int32 Y) { return Center(FIntPoint(X, Y)); };
    if (Name == TEXT("hall")) MoveHero(FVector::ZeroVector);
    else if (Name == TEXT("abbey"))
        MoveHero(HeroPosition.X < Cell(22, 30).X ? Steer(Cell(24, 30)) * (T < 1.f ? .5f : 1.f) : FVector::ZeroVector);
    else if (Name == TEXT("move"))
    {
        const FVector Goal = Cell(57, 30);
        if ((Fired == 0 && T > 1.3f) || (Fired == 1 && T > 3.1f) || (Fired == 2 && T > 4.7f))
        {
            Dodge(FVector(1, 0, 0));
            ++Fired;
        }
        MoveHero(HeroPosition.X < Goal.X ? FVector(1, FMath::Clamp((Goal.Y - HeroPosition.Y) / 200.f, -.4f, .4f), 0) : FVector::ZeroVector);
    }
    else if (Name == TEXT("nest"))
    {
        if (!Nests.IsValidIndex(TargetNest) || Nests[TargetNest].Health <= 0) MoveHero(FVector::ZeroVector);
        else
        {
            FDenNest& Nest = Nests[TargetNest];
            const FVector Aim = (Nest.Center - HeroPosition).GetSafeNormal2D();
            const float Dist = FVector::Dist2D(Nest.Center, HeroPosition);
            if (T > .5f && Dist < 330.f && T >= NextSwing)
            {
                Swing(!UsedHeavy && T > 1.3f ? 2 : 1);
                if (T > 1.3f) UsedHeavy = true;
                NextSwing = T + .22f;
            }
            if (T > 2.6f) DamageNest(Nest, 9999.f, true); // the collapse must land inside the shot
            MoveHero(Dist > 240.f ? Aim * .7f : FVector::ZeroVector, Aim);
        }
    }
    else if (Name == TEXT("treasure"))
    {
        // Run the gold piles, then throw open the gilded chest.
        for (int32 I = 0; I < Finds.Num(); ++I)
        {
            FDenFind& F = Finds[I];
            if (F.Taken) continue;
            const float Dist = FVector::Dist2D(Center(F.Cell), HeroPosition);
            if (F.Kind == EFindKind::Hoard && Dist < 200.f && T > .6f) ClaimFind(I);
            else if (F.Kind == EFindKind::Gilded && T > 2.8f && Dist < 420.f) ClaimFind(I);
        }
        const FVector Way[] = {Cell(47, 50), Cell(46, 51) + FVector(0, 120, 0), Cell(45, 52)};
        if (Fired < 2 && FVector::Dist2D(Way[Fired], HeroPosition) < 140.f) ++Fired;
        const FVector To = Way[FMath::Min(Fired, 2)] - HeroPosition;
        const bool Arrived = Fired >= 2 && To.Size2D() < 90.f;
        MoveHero(Arrived ? FVector::ZeroVector : To.GetSafeNormal2D() * .8f, Arrived ? FVector(1, 0, 0) : FVector::ZeroVector);
    }
    else if (Name == TEXT("outro")) MoveHero(FVector::ZeroVector);
    else FightNow();

    UpdateArmPose(Delta);
    if (!InHall)
    {
        Fight(Delta);
        UpdateTraps(Delta);
        UpdateNests(Delta);
        UpdateEnemies(Delta);
        UpdateBolts(Delta);
        Rehearse(Delta);
        StepFalls(Delta); // collapsing nests
    }
    UpdateEffects(Delta);
    UpdateCamera(Delta); // keeps wall fading, lamps and exploration in step before the cinematic override
    if (View)
    {
        const float Alpha = FMath::SmoothStep(0.f, 1.f, FMath::Clamp(T / S.Seconds, 0.f, 1.f));
        if (Name == TEXT("treasure"))
            Focus = FMath::Lerp((Cell(44, 51) + Cell(45, 52)) * .5f, Cell(46, 52), Alpha);
        else if (!InHall && Name != TEXT("nest"))
            Focus = FMath::VInterpTo(Focus, HeroPosition + FVector(Name == TEXT("mage") ? 260.f : 0.f, 0, 0), Delta, Name == TEXT("move") ? 9.f : 3.5f);
        const FVector Lens = Focus + FMath::Lerp(S.From, S.To, Alpha);
        View->SetActorLocationAndRotation(Lens, (Focus + FVector(0, 0, 70) - Lens).Rotation());
        View->GetCameraComponent()->SetFieldOfView(FMath::Lerp(S.FovFrom, S.FovTo, Alpha));
        auto& Grade = View->GetCameraComponent()->PostProcessSettings;
        Grade.bOverride_VignetteIntensity = true;
        Grade.VignetteIntensity = .55f;
        Grade.bOverride_BloomIntensity = true;
        Grade.BloomIntensity = .6f;
    }
    // The first moments of a scene still stream textures in; they sit under the fade.
    if (Beat > 3)
    {
        FScreenshotRequest::RequestScreenshot(FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Trailer/frames"),
            FString::Printf(TEXT("f%05d.png"), TrailerFrame)), false, false);
        ++TrailerFrame;
    }
    return;
}
