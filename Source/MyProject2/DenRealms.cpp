// Floor identity for the 15 expedition floors: mood (tint, light, fog), solid room dressing and themed set pieces.
#include "GoblinDen.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Engine/StaticMesh.h"

namespace
{
    constexpr float Step=330;
    struct FTheme { const TCHAR* Solid[4]; const TCHAR* Wall[3]; const TCHAR* Litter[3]; };
    // Realm 0 Rootvein, realm 1 Thornveil, realm 2 Cinder Orchard; five floors each.
    const FTheme Themes[15]={
        {{TEXT("CathedralPier"),TEXT("PColumn"),TEXT("PSarcophagus"),TEXT("PBrazier")},{TEXT("PBanner"),TEXT("PPew"),TEXT("PBrazier")},{TEXT("PUrn"),TEXT("PBones"),TEXT("PCrate")}},
        {{TEXT("PCrate"),TEXT("PForge"),TEXT("PCart"),TEXT("PBarrel")},{TEXT("PBanner"),TEXT("PBrazier"),TEXT("PCrate")},{TEXT("PBones"),TEXT("PBarrel"),TEXT("PCrate")}},
        {{TEXT("PSarcophagus"),TEXT("PPool"),TEXT("PColumn"),TEXT("PSarcophagus")},{TEXT("PBrazier"),TEXT("PBanner"),TEXT("PUrn")},{TEXT("PBones"),TEXT("PUrn"),TEXT("PBones")}},
        {{TEXT("PMushroom"),TEXT("PColumn"),TEXT("PMushroom"),TEXT("PStones")},{TEXT("PBanner"),TEXT("PBrazier"),TEXT("PPew")},{TEXT("PMushroom"),TEXT("PBones"),TEXT("PUrn")}},
        {{TEXT("PColumn"),TEXT("PSarcophagus"),TEXT("PBrazier"),TEXT("PColumn")},{TEXT("PBanner"),TEXT("PBrazier"),TEXT("PBanner")},{TEXT("PBones"),TEXT("PBones"),TEXT("PUrn")}},
        {{TEXT("PCottage"),TEXT("PWell"),TEXT("PCart"),TEXT("PCrate")},{TEXT("PBanner"),TEXT("PBarrel"),TEXT("PBrazier")},{TEXT("PBarrel"),TEXT("PCrate"),TEXT("PBones")}},
        {{TEXT("PStones"),TEXT("PMushroom"),TEXT("PStones"),TEXT("PWell")},{TEXT("PBrazier"),TEXT("PBanner"),TEXT("PBrazier")},{TEXT("PMushroom"),TEXT("PBones"),TEXT("PMushroom")}},
        {{TEXT("PPool"),TEXT("PColumn"),TEXT("PWell"),TEXT("PStones")},{TEXT("PArbor"),TEXT("PBanner"),TEXT("PUrn")},{TEXT("PUrn"),TEXT("PMushroom"),TEXT("PUrn")}},
        {{TEXT("PColumn"),TEXT("PCottage"),TEXT("PColumn"),TEXT("PBrazier")},{TEXT("PBanner"),TEXT("PBrazier"),TEXT("PPew")},{TEXT("PBones"),TEXT("PCrate"),TEXT("PUrn")}},
        {{TEXT("PStones"),TEXT("PColumn"),TEXT("PBrazier"),TEXT("PStones")},{TEXT("PBanner"),TEXT("PBanner"),TEXT("PBrazier")},{TEXT("PBones"),TEXT("PBones"),TEXT("PMushroom")}},
        {{TEXT("PObelisk"),TEXT("PCart"),TEXT("PColumn"),TEXT("PObelisk")},{TEXT("PBrazier"),TEXT("PBanner"),TEXT("PBrazier")},{TEXT("PBones"),TEXT("PUrn"),TEXT("PCrate")}},
        {{TEXT("PForge"),TEXT("PFurnace"),TEXT("PCrate"),TEXT("PForge")},{TEXT("PBrazier"),TEXT("PBarrel"),TEXT("PBanner")},{TEXT("PCrate"),TEXT("PBarrel"),TEXT("PBones")}},
        {{TEXT("PObelisk"),TEXT("PBrazier"),TEXT("PObelisk"),TEXT("PColumn")},{TEXT("PBrazier"),TEXT("PBrazier"),TEXT("PBanner")},{TEXT("PBones"),TEXT("PUrn"),TEXT("PBones")}},
        {{TEXT("PColumn"),TEXT("PObelisk"),TEXT("PBrazier"),TEXT("PColumn")},{TEXT("PBanner"),TEXT("PBrazier"),TEXT("PBanner")},{TEXT("PBones"),TEXT("PCrate"),TEXT("PBarrel")}},
        {{TEXT("PFurnace"),TEXT("PForge"),TEXT("PObelisk"),TEXT("PBrazier")},{TEXT("PBrazier"),TEXT("PBrazier"),TEXT("PBanner")},{TEXT("PBones"),TEXT("PCrate"),TEXT("PUrn")}},
    };
    // Stone multiplier, banner cloth, lamp, key light, fog inscatter, fog density.
    const FDenMood Neutral={FLinearColor(1,1,1),FLinearColor(.42,.04,.035),FLinearColor(1,.5,.15),FLinearColor(1,1,1),FLinearColor(1,1,1),1.f};
    const FDenMood Moods[15]={
        {FLinearColor(1.05,1,.9),FLinearColor(.45,.04,.035),FLinearColor(.68,.29,.095),FLinearColor(1,1,1),FLinearColor(1,1,1),1.f},
        {FLinearColor(.9,.8,.65),FLinearColor(.3,.17,.06),FLinearColor(.9,.42,.12),FLinearColor(1.04,.95,.85),FLinearColor(1.2,.9,.7),1.3f},
        {FLinearColor(.66,.95,1.0),FLinearColor(.04,.24,.24),FLinearColor(.2,.72,.66),FLinearColor(.78,.95,1.1),FLinearColor(.5,1,1.1),1.6f},
        {FLinearColor(.88,.72,1.05),FLinearColor(.26,.07,.4),FLinearColor(.5,.32,.95),FLinearColor(.9,.82,1.12),FLinearColor(.8,.6,1.25),1.25f},
        {FLinearColor(1.15,.68,.62),FLinearColor(.5,.02,.03),FLinearColor(1,.12,.07),FLinearColor(1.1,.78,.72),FLinearColor(1.3,.5,.45),1.5f},
        {FLinearColor(1,1,.9),FLinearColor(.45,.28,.07),FLinearColor(.9,.62,.22),FLinearColor(1,1,.95),FLinearColor(1,1,.9),.9f},
        {FLinearColor(.78,1,.84),FLinearColor(.08,.28,.1),FLinearColor(.3,.76,.45),FLinearColor(.88,1.04,.9),FLinearColor(.7,1.2,.8),1.5f},
        {FLinearColor(1,1.05,.95),FLinearColor(.4,.12,.3),FLinearColor(.58,.82,.3),FLinearColor(1.15,1.1,.95),FLinearColor(1,1.1,.9),.7f},
        {FLinearColor(.9,.92,1.0),FLinearColor(.25,.05,.06),FLinearColor(.92,.52,.2),FLinearColor(.95,.95,1.05),FLinearColor(1,.9,.85),1.f},
        {FLinearColor(1,.74,.8),FLinearColor(.5,.03,.1),FLinearColor(.92,.14,.26),FLinearColor(1.05,.8,.82),FLinearColor(1.1,.6,.7),1.35f},
        {FLinearColor(1,.95,.9),FLinearColor(.3,.12,.05),FLinearColor(1,.25,.075),FLinearColor(1,1,1),FLinearColor(1,1,1),1.f},
        {FLinearColor(.9,.85,.85),FLinearColor(.35,.1,.03),FLinearColor(1,.46,.1),FLinearColor(1,.95,.92),FLinearColor(1.2,.8,.7),1.1f},
        {FLinearColor(1.1,.8,.7),FLinearColor(.5,.05,.02),FLinearColor(1,.3,.05),FLinearColor(1.2,.85,.65),FLinearColor(1.25,.75,.55),1.15f},
        {FLinearColor(.85,.88,.96),FLinearColor(.12,.1,.2),FLinearColor(.95,.5,.25),FLinearColor(.96,.96,1.05),FLinearColor(.9,.9,1),1.f},
        {FLinearColor(1.2,.7,.5),FLinearColor(.5,.03,.01),FLinearColor(1,.2,.03),FLinearColor(1.2,.8,.6),FLinearColor(1.5,.6,.4),1.4f},
    };
    // Footprint scale so each prop fills a 330 cm cell.
    float Fit(const FString& Shape)
    {
        if(Shape==TEXT("PColumn")) return 1.4f;
        // Poly Haven props arrive at real-world size; the den is built a little larger than life.
        if(Shape==TEXT("PHCrate")) return 1.7f;
        if(Shape==TEXT("PHBucket")) return 1.9f;
        if(Shape==TEXT("PHCandle")) return 3.2f;
        if(Shape==TEXT("PHLantern")) return 2.2f;
        if(Shape==TEXT("PHCabinet")) return 1.05f;
        if(Shape==TEXT("PBrazier")) return 1.5f;
        if(Shape==TEXT("PSarcophagus")) return 1.15f;
        if(Shape==TEXT("PCrate")) return 1.5f;
        if(Shape==TEXT("PBarrel")) return 1.25f;
        if(Shape==TEXT("PForge")) return 1.3f;
        if(Shape==TEXT("PPool")) return 1.3f;
        if(Shape==TEXT("PWell")) return 1.4f;
        if(Shape==TEXT("PStones")) return 1.2f;
        if(Shape==TEXT("PMushroom")) return 1.25f;
        if(Shape==TEXT("PObelisk")) return 1.15f;
        if(Shape==TEXT("PCottage")) return 1.0f;
        if(Shape==TEXT("PFurnace")) return .95f;
        return 1.f;
    }
    uint32 Hash(int X,int Y,int Salt) { return uint32(X*73856093) ^ uint32(Y*19349663) ^ uint32(Salt*83492791); }
}

const FDenMood& AGoblinDenMode::Mood() const
{
    return IsExpedition() ? Moods[FMath::Clamp(Level*5+FloorIndex,0,14)] : Neutral;
}

// Free-standing cover inside rooms. A solid cell is drawn as floor plus a prop and cannot be walked.
// Cells are only taken when all eight neighbours are open and no objective is near, and solids never
// touch each other, so every route the plan tests keeps its width.
void AGoblinDenMode::StampSolids()
{
    auto& D=Expedition;
    D.Solids.Reset();
    TArray<FIntPoint> Keep={D.Start,D.Oath,D.Crossing,D.Gate,D.Boss,D.Exit,D.Secret,D.Cache,D.FirstPack,D.SecretEntry,D.VaultEntry};
    Keep.Append(D.Rooms); // enemies start at room centres
    Keep.Append(D.Nests);
    for(const FDenTrapCell& T:D.Traps) Keep.Add(T.Cell);
    TArray<FIntPoint> Pickups; for(const FDenFind& F:Finds) Pickups.Add(F.Cell);
    const auto Open=[&](int X,int Y)
    {
        if(X<2 || Y<2 || X>=D.Width-2 || Y>=D.Height-2) return false;
        for(int J=-1;J<=1;++J) for(int I=-1;I<=1;++I) if(D.Cells[(Y+J)*D.Width+X+I]!=1) return false;
        for(const FIntPoint& K:Keep) if(FMath::Abs(K.X-X)<=1 && FMath::Abs(K.Y-Y)<=1) return false;
        for(const FIntPoint& K:Pickups) if(K.X==X && K.Y==Y) return false;
        for(const FIntPoint& S:D.Solids) if(FMath::Abs(S.X-X)<=1 && FMath::Abs(S.Y-Y)<=1) return false;
        return true;
    };
    const auto Stamp=[&](int X,int Y)
    {
        // A cell that is taken (objective, nest ring) nudges the pillar one cell sideways.
        for(const FIntPoint Nudge:{FIntPoint(0,0),FIntPoint(1,0),FIntPoint(-1,0),FIntPoint(0,1),FIntPoint(0,-1)})
            if(Open(X+Nudge.X,Y+Nudge.Y))
            {
                D.Cells[(Y+Nudge.Y)*D.Width+X+Nudge.X]=8;
                D.Solids.Add({X+Nudge.X,Y+Nudge.Y});
                return;
            }
    };
    for(int Id=0;Id<D.Rooms.Num();++Id)
    {
        if(Id==4 || Id==5) continue; // arrival hall and oath hall stay open
        const FIntPoint P=D.Rooms[Id];
        // Pillar lattices on a three-cell pitch leave two-cell lanes between solids.
        const int Style=(Id*3+FloorIndex*2+Level)%7;
        for(int J=-2;J<=2;++J) for(int I=-1;I<=1;++I)
        {
            bool Put=false;
            switch(Style)
            {
                case 0: Put=I!=0; break;                               // twin colonnades
                case 1: Put=((I+J)&1)==0; break;                       // checkerboard
                case 2: Put=I!=0 && J!=0; break;                       // four-post hall
                case 3: Put=J!=0; break;                               // rows
                case 4: Put=((I*7+J*13+Id)&1)==0; break;               // scattered
                case 5: Put=(I==0)!=(J==0); break;                     // cross
                default: break;                                        // bare room
            }
            if(Put) Stamp(P.X+I*3,P.Y+J*3);
        }
    }
}

FName AGoblinDenMode::Tinted(FName Source,const TCHAR* Key,FLinearColor Mul)
{
    UMaterialInterface* Base=Surfaces.FindRef(Source);
    if(!Base) return Source;
    const TCHAR* Param=TEXT("Pigment");
    FLinearColor Old;
    if(!Base->GetVectorParameterValue(FHashedMaterialParameterInfo(Param),Old)) { Param=TEXT("Color"); if(!Base->GetVectorParameterValue(FHashedMaterialParameterInfo(Param),Old)) return Source; }
    UMaterialInstanceDynamic* Mat=UMaterialInstanceDynamic::Create(Base,this);
    Mat->SetVectorParameterValue(Param,FLinearColor(Old.R*Mul.R,Old.G*Mul.G,Old.B*Mul.B,Old.A));
    Surfaces.Add(Key,Mat);
    return Key;
}

void AGoblinDenMode::DressRealm(TFunctionRef<void(AActor*,FName,FName,FVector,FVector,FRotator,bool)> Put,AActor* Parent)
{
    if(FParse::Param(FCommandLine::Get(),TEXT("DenNoDress"))) return; // A/B switch for frame-time checks
    const FDenMood& M=Mood();
    const FTheme& T=Themes[FMath::Clamp(Level*5+FloorIndex,0,14)];
    const int Salt=Level*5+FloorIndex;
    // Per-floor skins for the prop slots that should change colour.
    if(UMaterialInterface* Src=Surfaces.FindRef(TEXT("MI_PStone")))
    {
        FLinearColor Old(.5,.48,.44,1);
        Src->GetVectorParameterValue(FHashedMaterialParameterInfo(TEXT("Pigment")),Old);
        UMaterialInstanceDynamic* Mat=UMaterialInstanceDynamic::Create(Src,this);
        Mat->SetVectorParameterValue(TEXT("Pigment"),FLinearColor(Old.R*M.Stone.R,Old.G*M.Stone.G,Old.B*M.Stone.B,1));
        Surfaces.Add(TEXT("Skin_PStone"),Mat);
    }
    if(UMaterialInterface* Src=Surfaces.FindRef(TEXT("MI_PCloth")))
    {
        UMaterialInstanceDynamic* Mat=UMaterialInstanceDynamic::Create(Src,this);
        Mat->SetVectorParameterValue(TEXT("Tint"),M.Cloth);
        Surfaces.Add(TEXT("Skin_PCloth"),Mat);
    }
    const auto Kind=[&](int X,int Y)->int
    {
        return X<0 || Y<0 || X>=Layout->Width || Y>=Layout->Height ? 0 : int(Layout->Cells[Y*Layout->Width+X]);
    };
    const auto Pick=[&](const TCHAR* Name,const TCHAR* Fallback)->FName { return Shapes.Contains(Name) ? FName(Name) : FName(Fallback); };
    int Burning=0, Windows=0;
    const auto Zone=[&](int X,int Y)->uint8
    {
        return Layout->Zones.Num() && X>=0 && Y>=0 && X<Layout->Width && Y<Layout->Height ? Layout->Zones[Y*Layout->Width+X] : uint8(DenZone::None);
    };
    // Handmade floors place their own props; generated floors draw themed cover on each solid cell.
    for(const FDenProp& Prop:Layout->Props)
    {
        const FName Shape=Pick(*Prop.Shape.ToString(),TEXT("CathedralPier"));
        const FVector At=Center(Prop.Cell);
        Put(Parent,Shape,NAME_None,At+FVector(0,0,1),FVector(100*Prop.Scale*(Shape.ToString().StartsWith(TEXT("PH"))?Fit(Shape.ToString()):1.f)),FRotator(0,Prop.Yaw,0),Prop.Solid);
        if(Prop.Lit && Burning<8) { Lamp(Parent,At+FVector(0,0,Prop.Shape==TEXT("PAltar")?190.f:130.f),Prop.Shape==TEXT("PAltar")?FLinearColor(1,.08,.05):M.Lamp,2600,600,false); ++Burning; }
    }
    for(const FIntPoint& S:Layout->Solids)
    {
        if(Layout->Handmade) break;
        const uint32 H=Hash(S.X,S.Y,Salt);
        const FName Shape=Pick(T.Solid[H%4],TEXT("CathedralPier"));
        const FVector At=Center(S);
        Put(Parent,Shape,NAME_None,At+FVector(0,0,1),FVector(100*Fit(Shape.ToString())),FRotator(0,float((H>>3)%4*90+int((H>>9)%25)-12),0),true);
        if(Shape==TEXT("PBrazier") && Burning<6) { Lamp(Parent,At+FVector(0,0,150),M.Lamp,2400,560,false); ++Burning; }
    }
    // Broken vault ribs project over the sides of the tunnel. The centre
    // stays open overhead even at the closest combat zoom.
    if(Shapes.Contains(TEXT("VaultSpring")))
    {
        const auto Wall=[&](int X,int Y)
        {
            return (Kind(X,Y)==0 || Kind(X,Y)==9) && Zone(X,Y)!=DenZone::Chasm;
        };
        for(int Y=2;Y<Layout->Height-2;++Y) for(int X=2;X<Layout->Width-2;++X)
        {
            if(Kind(X,Y)!=1 || Zone(X,Y)==DenZone::Bridge) continue;
            const FVector P=Center({X,Y});
            const bool Tunnel=Kind(X,Y-1)==1 && Kind(X,Y+1)==1 && Y%3==1;
            const bool Gallery=Kind(X-1,Y)==1 && Kind(X+1,Y)==1 && X%3==0;
            for(int Span:{1,2})
            {
                const bool NS=Tunnel && Wall(X-Span,Y) && Wall(X+Span,Y)
                    && (Span==1 || (Kind(X-1,Y)==1 && Kind(X+1,Y)==1));
                const bool EW=Gallery && Wall(X,Y-Span) && Wall(X,Y+Span)
                    && (Span==1 || (Kind(X,Y-1)==1 && Kind(X,Y+1)==1));
                if(!NS && !EW) continue;
                const FVector Axis=NS?FVector::ForwardVector:FVector::RightVector;
                for(int S:{-1,1})
                {
                    const FVector Edge=P+Axis*S*((Span-.5)*Step-13);
                    const float Height=EW && S==1?36.f:92.f;
                    Put(Parent,TEXT("VaultSpring"),NAME_None,Edge,FVector(Span==1?80:134,115,Height),(-Axis*S).Rotation(),false);
                }
                // Footings stay at the edges so a gallery reads as one continuous floor.
                for(int S:{-1,1})
                    Put(Parent,TEXT("Block"),TEXT("Skin_PStone"),P+Axis*S*((Span-.5)*Step-36)+FVector(0,0,3),
                        FVector(80,104,9),Axis.Rotation(),false);
                break;
            }
        }
    }
    // Recessed crypt niches on solid cells, keeping the passage itself clear.
    for(int Y=2;Y<Layout->Height-2;++Y) for(int X=2;X<Layout->Width-2;++X)
    {
        if(Kind(X,Y)!=9 || Kind(X,Y+1)!=1 || (X+Y*5)%7!=0) continue;
        const FVector Foot=Center({X,Y})+FVector(0,159,0);
        Put(Parent,Level==0?TEXT("PSarcophagus"):Level==1?TEXT("PCage"):TEXT("PFurnace"),
            NAME_None,Foot,FVector(57),FRotator(0,90,0),false);
    }
    // Wall-side set dressing in wide spaces only, so corridors stay clear.
    FRandomStream R(6113+Salt*97);
    const FIntPoint Dirs[]={{1,0},{-1,0},{0,1},{0,-1}};
    for(int Y=2;Y<Layout->Height-2;++Y) for(int X=2;X<Layout->Width-2;++X)
    {
        if(Kind(X,Y)!=1) continue;
        for(const FIntPoint& D:Dirs)
        {
            if(Kind(X+D.X,Y+D.Y)!=0) continue;
            if(Zone(X+D.X,Y+D.Y)==DenZone::Chasm || Zone(X,Y)==DenZone::Bridge) continue; // cliff edges stay clear
            if(Kind(X-D.X,Y-D.Y)!=1 || Kind(X-2*D.X,Y-2*D.Y)!=1) continue;
            if(Kind(X+D.Y,Y+D.X)!=1 || Kind(X-D.Y,Y-D.X)!=1) continue; // not a corner
            const float Roll=R.FRand();
            const uint8 Here=Zone(X,Y);
            const bool Busy=Here==DenZone::Barracks || Here==DenZone::Camp || Here==DenZone::Cathedral || Here==DenZone::Treasury;
            if(Roll>(Layout->Handmade && Busy ? .5f : .34f)) continue;
            const FVector Out(D.X,D.Y,0);
            const bool Large=Roll<.17f;
            FName Shape=Pick(Large ? T.Wall[R.RandRange(0,2)] : T.Litter[R.RandRange(0,2)],TEXT("VesperFern"));
            if(Layout->Handmade)
            {
                // Each Abbey place furnishes its own walls.
                static const TCHAR* ByZone[][3]={
                    {TEXT("PBanner"),TEXT("PUrn"),TEXT("PBones")},          // corridors
                    {TEXT("PBanner"),TEXT("PColumn"),TEXT("PStones")},      // entrance
                    {TEXT("PColumn"),TEXT("PUrn"),TEXT("PStones")},         // courtyard
                    {TEXT("PRack"),TEXT("PArmour"),TEXT("PHCabinet")},      // barracks
                    {TEXT("PUrn"),TEXT("PHCandle"),TEXT("PSarcophagus")},   // catacombs
                    {TEXT("PStones"),TEXT("PBones"),TEXT("PUrn")},          // chasm ledges
                    {TEXT("PBones"),TEXT("PBones"),TEXT("PBones")},         // bridges (never used)
                    {TEXT("PCage"),TEXT("PHCrate"),TEXT("PHBucket")},       // camp
                    {TEXT("PStatue"),TEXT("PUrn"),TEXT("PGold")},           // treasury
                    {TEXT("PGlass"),TEXT("PGlass"),TEXT("PHCandle")}};      // cathedral
                Shape=Pick(ByZone[FMath::Min<int>(Here,9)][R.RandRange(0,2)],TEXT("VesperFern"));
                if(Shape==TEXT("PGold")) { Put(Parent,Shape,NAME_None,Center({X,Y})+Out*80,FVector(45),FRotator(0,R.FRandRange(0,360),0),false); break; }
                if(Shape==TEXT("PGlass"))
                {
                    // Stained glass sits in the wall face itself and throws coloured light into the nave.
                    Put(Parent,Shape,NAME_None,Center({X,Y})+Out*150,FVector(100),FRotator(0,(-Out).Rotation().Yaw,0),false);
                    if(Windows<5) { Lamp(Parent,Center({X,Y})+Out*40+FVector(0,0,260),Windows%2?FLinearColor(.95,.18,.12):FLinearColor(.3,.45,1),2600,620,false); ++Windows; }
                    break;
                }
            }
            const float Inset=Large ? 74.f : 92.f;
            Put(Parent,Shape,NAME_None,Center({X,Y})+Out*(165-Inset)+FVector(R.FRandRange(-20,20)*FMath::Abs(float(D.Y)),R.FRandRange(-20,20)*FMath::Abs(float(D.X)),0),
                FVector(100*Fit(Shape.ToString())*R.FRandRange(.9f,1.12f)),FRotator(0,(-Out).Rotation().Yaw+R.FRandRange(-8,8),0),false);
            break;
        }
    }
    // Low litter on open floor: bones, small urns, fungus. Never tall enough to hide the player.
    for(int Y=2;Y<Layout->Height-2;++Y) for(int X=2;X<Layout->Width-2;++X)
    {
        if(Kind(X,Y)!=1 || R.FRand()>.09f || Zone(X,Y)==DenZone::Catacombs) continue;
        bool Open=true;
        for(int J=-1;J<=1;++J) for(int I=-1;I<=1;++I) if(Kind(X+I,Y+J)!=1) Open=false;
        if(!Open) continue;
        const TCHAR* Low[]={TEXT("PBones"),TEXT("PBones"),T.Litter[0]};
        const FName Shape=Pick(Low[R.RandRange(0,2)],TEXT("PBones"));
        const FString Name=Shape.ToString();
        if(Name==TEXT("PCrate") || Name==TEXT("PBarrel")) continue;
        Put(Parent,Shape,NAME_None,Center({X,Y})+FVector(R.FRandRange(-120,120),R.FRandRange(-120,120),0),FVector(100*Fit(Name)*R.FRandRange(.8f,1.2f)),FRotator(0,R.FRandRange(0,360),0),false);
    }
    // Boss arena: a ring of braziers and banners, and a signature set piece on the last floor of each realm.
    const FVector Arena=Center(Layout->Boss);
    for(int I=0;I<8;++I)
    {
        const FVector Ray=FVector::ForwardVector.RotateAngleAxis(I*45.f+22.5f,FVector::UpVector);
        const FName Shape=Pick(I%2 ? TEXT("PBanner") : TEXT("PBrazier"),TEXT("VesperLamp"));
        const FVector At=Arena+Ray*(Step*4.9f);
        Put(Parent,Shape,NAME_None,At,FVector(100*Fit(Shape.ToString())),FRotator(0,(-Ray).Rotation().Yaw,0),true);
        if(Shape==TEXT("PBrazier") && Burning<10) { Lamp(Parent,At+FVector(0,0,150),M.Lamp,2800,640,false); ++Burning; }
    }
    UE_LOG(LogTemp,Display,TEXT("DEN DRESS floor %d solids %d lamps %d"),Salt,Layout->Solids.Num(),Burning);
    if(FloorIndex==4)
    {
        // Low relief inside the combat circle. Tall silhouettes sit beyond reinforcement landings.
        for(int I=0;I<12;++I)
        {
            const FVector Ray=FVector::ForwardVector.RotateAngleAxis(I*30,FVector::UpVector);
            if(Level==0)
            {
                Put(Parent,TEXT("Block"),TEXT("Ivory"),Arena+Ray*526+FVector(0,0,2),FVector(538,7,3),Ray.Rotation(),false);
                Put(Parent,TEXT("Block"),TEXT("Ivory"),Arena+Ray*773+FVector(0,0,3),FVector(6,414,3),Ray.Rotation(),false);
            }
            else if(Level==1)
                Put(Parent,TEXT("AutumnDrift"),NAME_None,Arena+Ray*(655+I%3*115),FVector(205),Ray.Rotation(),false);
            else
                Put(Parent,TEXT("Block"),TEXT("Rust"),Arena+Ray*680+FVector(0,0,2),FVector(730,53,3),Ray.Rotation(),false);
            if(I%3==0) continue;
            const FName Rim=Level==0?TEXT("RVBower"):Level==1?TEXT("TVSnag"):TEXT("PFurnace");
            Put(Parent,Rim,NAME_None,Arena+Ray*1460,FVector(Level==2?72:125),(-Ray).Rotation(),false);
        }
        const TCHAR* Signature[]={TEXT("PColumn"),TEXT("PThrone"),TEXT("PFurnace")};
        const FName Shape=Pick(Signature[Level],TEXT("CathedralPier"));
        for(int Side:{-1,1})
            Put(Parent,Shape,NAME_None,Arena+FVector(Step*3.2f,Side*Step*3.6f,0),FVector(100*(Shape==TEXT("PThrone")?.8f:Fit(Shape.ToString()))),FRotator(0,Side>0?-135.f:135.f,0),true);
    }
}
