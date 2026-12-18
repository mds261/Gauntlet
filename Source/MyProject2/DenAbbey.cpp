#include "GoblinDen.h"

// Forgotten Abbey (Rootvein floor 1): the handmade showcase floor. Eight places instead of a room grid:
//   Ruined Entrance (west)       broken gate, warden statues, an abandoned wagon
//   Monastery Courtyard          cloister colonnade, fountain, the oath fire, a raider camp
//   Abandoned Barracks (NW)      bunk rooms, weapon racks, armour stands, the north key
//   Flooded Catacombs (SW)       shallow water, tomb rows, an underground fall, the south key
//   Goblin Encampment (N)        tents, cooking fires, cages, stolen treasure
//   The Great Chasm (centre-E)   ledges, an island, three plank bridges over the abyss
//   Forgotten Treasury (S)       guardian statues, trapped chests, the sealed vault
//   Corrupted Cathedral (E)      nave, aisles, stained glass, broken altar, boss and exit
// Cells: 0 void, 1 floor, 2 gate, 3/4 reliquary passage/door, 5 pier, 6/7 vault door/vault, 8 solid prop.
// RunSeed moves the reliquary (one of three walls), the waystone pair (one of three) and one mimic.
void AGoblinDenMode::PlanAbbey()
{
    auto& D=Expedition;
    D.Handmade=true;
    D.Zones.Init(DenZone::None,D.Width*D.Height);
    FRandomStream Luck(RunSeed*131+977);
    const auto Idx=[&](int X,int Y){ return Y*D.Width+X; };
    // Fill a rectangle (inclusive) with a cell kind and zone.
    const auto Fill=[&](int X0,int Y0,int X1,int Y1,uint8 Zone,uint8 Kind=1)
    {
        for(int Y=Y0;Y<=Y1;++Y) for(int X=X0;X<=X1;++X) { D.Cells[Idx(X,Y)]=Kind; D.Zones[Idx(X,Y)]=Zone; }
    };
    const auto Tag=[&](int X0,int Y0,int X1,int Y1,uint8 Zone)
    {
        for(int Y=Y0;Y<=Y1;++Y) for(int X=X0;X<=X1;++X) if(!D.Cells[Idx(X,Y)]) D.Zones[Idx(X,Y)]=Zone;
    };

    // ---- Ruined Entrance and the processional
    Fill(4,25,13,35,DenZone::Entrance);
    Fill(4,25,5,26,DenZone::Entrance,0); Fill(4,34,5,35,DenZone::Entrance,0);   // fallen corners
    Fill(2,29,3,31,DenZone::Entrance);                                 // the broken outer gate
    Fill(14,28,17,32,DenZone::Entrance);
    for(int X:{15,17}) for(int Y:{28,32}) D.Cells[Idx(X,Y)]=5; // processional piers
    // ---- Monastery Courtyard with a ruined cloister colonnade
    Fill(18,19,34,41,DenZone::Courtyard);
    for(int Y=22;Y<=38;Y+=2) for(int X:{21,31}) if(Luck.FRand()>.22f) D.Cells[Idx(X,Y)]=5;
    for(int X=23;X<=29;X+=2) for(int Y:{22,38}) if(Luck.FRand()>.22f) D.Cells[Idx(X,Y)]=5;
    // ---- Abandoned Barracks: a hall and two bunk rooms split by a wall
    Fill(5,4,18,15,DenZone::Barracks);
    Fill(10,4,12,9,DenZone::Barracks,0);
    // ---- Goblin Encampment
    Fill(30,4,50,15,DenZone::Camp);
    Fill(30,4,32,6,DenZone::Camp,0);
    // ---- Flooded Catacombs
    Fill(5,45,22,56,DenZone::Catacombs);
    // ---- Forgotten Treasury: hall, an antechamber strip to the south bridge, and the sealed vault
    Fill(28,45,38,56,DenZone::Treasury);
    Fill(39,45,50,47,DenZone::Treasury);
    Fill(41,49,48,55,DenZone::Treasury,7);
    D.Cells[Idx(40,52)]=7; D.Zones[Idx(40,52)]=DenZone::Treasury;
    D.Cells[Idx(39,52)]=6; D.Zones[Idx(39,52)]=DenZone::Treasury;
    // ---- The Great Chasm: every void cell here is open drop, not wall
    Tag(35,16,58,44,DenZone::Chasm);
    Fill(35,22,38,38,DenZone::Chasm);         // west ledge off the courtyard
    Fill(44,26,49,34,DenZone::Chasm);         // the island
    Fill(55,24,57,36,DenZone::Chasm);         // east ledge before the cathedral
    Fill(39,30,43,30,DenZone::Bridge); Fill(50,30,54,30,DenZone::Bridge);   // east-west crossing
    Fill(46,16,46,25,DenZone::Bridge);                             // north bridge from the camp
    Fill(47,35,47,44,DenZone::Bridge);                             // south bridge to the treasury
    // ---- Corrupted Cathedral behind the guardian gate
    Fill(58,30,58,30,DenZone::None);
    Fill(60,20,77,40,DenZone::Cathedral);
    for(int X=62;X<=74;X+=3) for(int Y:{24,36}) D.Cells[Idx(X,Y)]=5; // nave arcades
    D.Cells[Idx(59,30)]=2;
    // ---- Corridors
    Fill(7,16,9,24,DenZone::None);    // barracks - entrance
    Fill(7,36,9,44,DenZone::None);    // entrance - catacombs
    Fill(19,8,29,10,DenZone::None);   // barracks - camp
    Fill(14,16,16,20,DenZone::None); Fill(17,18,17,20,DenZone::None); // barracks - courtyard
    Fill(28,16,30,18,DenZone::None);  // camp - courtyard
    Fill(20,42,22,44,DenZone::None);  // courtyard - catacombs
    Fill(30,42,32,44,DenZone::None);  // courtyard - treasury
    Fill(23,50,27,52,DenZone::None);  // catacombs - treasury

    // ---- Hidden reliquary: one of three cracked walls per run
    struct FNiche { FIntPoint Door, Pass, Cache; int Face; int X0,Y0,X1,Y1; };
    const FNiche Niches[]={
        {{4,12},{3,12},{1,12}, 1, 1,10,2,14},   // behind the barracks west wall
        {{4,50},{3,50},{1,50}, 1, 1,48,2,52},   // behind the catacomb west wall
        {{51,10},{52,10},{54,10},-1, 53,8,55,12} // behind the camp's east palisade
    };
    const FNiche& N=Niches[Luck.RandRange(0,2)];
    Fill(N.X0,N.Y0,N.X1,N.Y1,DenZone::None,3);
    D.Cells[Idx(N.Pass.X,N.Pass.Y)]=3; D.Cells[Idx(N.Door.X,N.Door.Y)]=4;
    D.Secret=N.Door; D.Cache=N.Cache; D.SecretFace=N.Face; D.SecretEntry=N.Door+FIntPoint(N.Face,0);

    D.Start={7,30}; D.FirstPack={11,30}; D.Crossing={15,30}; D.Oath={26,34};
    D.Gate={59,30}; D.Boss={69,30}; D.Exit={76,30};
    D.Vault={44,52}; D.VaultDoor={39,52}; D.VaultEntry={38,52};
    // Room anchors: 2, 6 and 7 hold the elites; 4 and 5 are the arrival and oath halls.
    D.Rooms={{11,12},{26,21},{40,9},{14,50},{8,30},{26,30},{47,31},{33,51},{36,30},{56,30},{68,30},{44,52}};
    D.Nests={{11,13},{33,10},{42,9},{48,12},{20,21},{32,39},{46,28},{20,47},{14,55},{33,50}};
    D.Traps={{{8,20},0},{{8,40},1},{{24,9},2},{{31,43},3},{{25,51},0},{{16,18},1}};

    // ---- Finds. The vault door comes first so its prompt wins at the door.
    const auto Put=[&](int X,int Y,EFindKind Kind){ Finds.Add({{X,Y},Kind}); };
    Put(39,52,EFindKind::Wall);
    Put(44,52,EFindKind::Gold);                       // the vault chest
    for(const FIntPoint H:{FIntPoint(42,50),FIntPoint(47,50),FIntPoint(42,54),FIntPoint(47,54)}) Put(H.X,H.Y,EFindKind::Hoard);
    Put(46,52,EFindKind::Gilded);
    Put(15,7,EFindKind::Key); Put(19,54,EFindKind::Key);
    Put(23,30,EFindKind::Shrine);
    Put(10,33,EFindKind::Supplies);
    Put(7,7,EFindKind::Gold); Put(45,10,EFindKind::Gold); Put(30,47,EFindKind::Gold); Put(36,55,EFindKind::Gold);
    Put(40,13,EFindKind::Cursed); Put(6,55,EFindKind::Cursed);
    Put(14,13,EFindKind::Rations); Put(36,8,EFindKind::Rations); Put(47,32,EFindKind::Rations); Put(14,53,EFindKind::Rations);
    Put(34,40,EFindKind::Hoard);                      // spilled loot by the raiders' fire
    const FIntPoint Ways[][2]={{{16,14},{16,46}},{{33,8},{31,55}},{{6,14},{40,46}}};
    const int W=Luck.RandRange(0,2);
    Put(Ways[W][0].X,Ways[W][0].Y,EFindKind::Waystone); Put(Ways[W][1].X,Ways[W][1].Y,EFindKind::Waystone);
    // One of the four ordinary chests is a mimic on every run.
    {
        TArray<int32> Plain;
        for(int I=0;I<Finds.Num();++I) if(Finds[I].Kind==EFindKind::Gold && Finds[I].Cell!=D.Vault) Plain.Add(I);
        Finds[Plain[Luck.RandRange(0,Plain.Num()-1)]].Kind=EFindKind::Mimic;
    }

    // ---- Hand-placed props. Solid ones become value-8 cover cells.
    const auto Prop=[&](int X,int Y,const TCHAR* Shape,float Yaw,float Scale,bool Solid,bool Lit=false)
    {
        D.Props.Add({{X,Y},Shape,Yaw,Scale,Solid,Lit});
        if(Solid && D.Cells[Idx(X,Y)]==1) { D.Cells[Idx(X,Y)]=8; D.Solids.Add({X,Y}); }
    };
    // Entrance
    Prop(2,30,TEXT("PGateRuin"),0,1.f,false);
    Prop(6,27,TEXT("PStatue"),0,1.f,true); Prop(6,33,TEXT("PStatue"),0,1.f,true);
    Prop(11,27,TEXT("PCart"),32,1.1f,true); Prop(12,34,TEXT("PStones"),0,1.2f,true);
    Prop(9,26,TEXT("PBanner"),90,1.f,false); Prop(9,34,TEXT("PBanner"),-90,1.f,false);
    Prop(5,28,TEXT("PHLantern"),20,1.f,false,true); Prop(12,32,TEXT("PHLantern"),-15,1.f,false,true);
    Prop(13,27,TEXT("PHBucket"),0,1.f,false);
    // Courtyard
    Prop(26,27,TEXT("PFountain"),22.5f,1.f,true);
    Prop(24,37,TEXT("PCampfire"),0,1.f,false,true); Prop(29,36,TEXT("PTent"),200,.9f,true);
    for(int Y=22;Y<=38;Y+=4) for(int X:{21,31}) if(D.Cells[Idx(X,Y)]==1 && Luck.FRand()<.6f) Prop(X,Y,TEXT("PColumn"),Luck.FRandRange(0,360),1.25f,true);
    Prop(19,40,TEXT("PCrate"),15,1.2f,true); Prop(33,20,TEXT("PBarrel"),0,1.2f,true);
    // Barracks
    for(int X:{6,8,14,17}) Prop(X,4,TEXT("PBunk"),0,1.f,true);
    Prop(6,9,TEXT("PCrate"),0,1.1f,true); Prop(17,9,TEXT("PBarrel"),40,1.1f,true);
    Prop(11,11,TEXT("PPew"),90,.9f,false);
    Prop(16,12,TEXT("PBrazier"),0,1.3f,true,true);
    Prop(13,4,TEXT("PHCabinet"),0,1.f,true); Prop(5,13,TEXT("PHCabinet"),-90,1.f,true);
    Prop(7,10,TEXT("PHBucket"),30,1.f,false);
    // Camp
    Prop(35,7,TEXT("PTent"),160,1.f,true); Prop(41,5,TEXT("PTent"),190,1.f,true); Prop(47,7,TEXT("PTent"),230,.95f,true); Prop(44,14,TEXT("PTent"),20,.9f,true);
    Prop(39,10,TEXT("PCampfire"),0,1.f,false,true); Prop(37,13,TEXT("PCampfire"),40,.9f,false,true);
    Prop(50,5,TEXT("PCage"),-90,1.f,true); Prop(33,14,TEXT("PCage"),15,1.f,true); Prop(50,14,TEXT("PCage"),-80,.9f,true);
    Prop(38,14,TEXT("PGold"),0,.55f,false); Prop(31,11,TEXT("PHCrate"),-10,1.f,true);
    Prop(34,12,TEXT("PHCrate"),75,1.f,true); Prop(48,9,TEXT("PHCrate"),15,1.f,true); Prop(40,11,TEXT("PHBucket"),0,1.f,false);
    Prop(43,7,TEXT("PHLantern"),0,1.f,false,true);
    // Catacombs: tomb rows, a fall in the north-west corner
    for(int X:{9,12,15,18}) for(int Y:{48,53}) Prop(X,Y,TEXT("PSarcophagus"),0,1.05f,true);
    Prop(5,45,TEXT("PFall"),0,1.f,true);
    for(const FIntPoint C:{FIntPoint(10,48),FIntPoint(16,53),FIntPoint(13,49)}) Prop(C.X,C.Y,TEXT("PHCandle"),Luck.FRandRange(0,360),1.f,false);
    // Chasm: broken columns on the island corners, a warden on each ledge
    for(int X:{44,49}) for(int Y:{26,34}) Prop(X,Y,TEXT("PColumn"),Luck.FRandRange(0,360),1.3f,true);
    Prop(35,23,TEXT("PStatue"),-45,1.f,true); Prop(57,35,TEXT("PStatue"),135,1.f,true);
    // Treasury and vault
    Prop(28,56,TEXT("PStatue"),45,1.f,true); Prop(38,56,TEXT("PStatue"),135,1.f,true); Prop(28,45,TEXT("PStatue"),-45,1.f,true);
    for(int X:{41,48}) for(int Y:{49,55}) { D.Props.Add({{X,Y},TEXT("PStatue"),X<44?(Y<52?-45.f:45.f):(Y<52?-135.f:135.f),.95f,true,false}); D.Cells[Idx(X,Y)]=8; D.Solids.Add({X,Y}); }
    Prop(34,48,TEXT("PGold"),0,.5f,false); Prop(45,46,TEXT("PUrn"),0,1.f,false);
    Prop(33,45,TEXT("PHCabinet"),180,1.f,true); Prop(30,52,TEXT("PHCrate"),90,1.f,true);
    // Cathedral: aisle pews, broken altar in the north apse
    for(int X=62;X<=74;X+=3) for(int Y:{21,39}) if(Y==39 || X<67) Prop(X,Y,TEXT("PPew"),90,1.f,true);
    Prop(69,22,TEXT("PAltar"),0,1.f,false,true);
    for(const FIntPoint C:{FIntPoint(67,22),FIntPoint(71,22),FIntPoint(68,23),FIntPoint(70,23)}) Prop(C.X,C.Y,TEXT("PHCandle"),0,1.f,false);
}
