#include "GoblinDen.h"

// Each run of wall is tested on the gameplay grid. Preserve every connected
// floor cell on both sides of the locked gate, including the random key paths.
void AGoblinDenMode::PartitionRooms()
{
    auto& D=Expedition;
    const int W=D.Width;
    TSet<FIntPoint> Keep={D.Start,D.FirstPack,D.Gate,D.Exit,D.Boss,D.Oath,D.Crossing,
        D.SecretEntry,D.VaultEntry,D.Gate+FIntPoint(-1,0),D.Gate+FIntPoint(1,0)};
    for(auto P:D.Rooms) Keep.Add(P);
    for(const auto& F:Finds) Keep.Add(F.Cell);
    for(const auto& T:D.Traps) Keep.Add(T.Cell);
    for(const auto& P:D.Props) Keep.Add(P.Cell);
    for(auto P:D.Nests)
    {
        Keep.Add(P);
        Keep.Add(P+FIntPoint(1,0)); // brood opening
    }
    // A multi-source check preserves both wings even before the gate opens.
    TArray<int> Queue;
    TArray<uint8> Seen;
    auto Reachable=[&]()
    {
        Queue.Reset();
        Seen.Init(0,D.Cells.Num());
        for(auto P:{D.Start,D.Boss})
        {
            int I=P.Y*W+P.X;
            Queue.Add(I); Seen[I]=1;
        }
        for(int I=0;I<Queue.Num();++I)
        {
            const int K=Queue[I];
            // All map templates have a sealed outer border.
            for(int J:{K-1,K+1,K-W,K+W})
                if(!Seen[J] && D.Cells[J]==1) { Seen[J]=1; Queue.Add(J); }
        }
        return Queue.Num();
    };
    int Remaining=Reachable();
    auto Run=[&](int X,int Y,int DX,int DY,int Length)
    {
        TArray<int,TInlineAllocator<24>> Changed;
        for(int I=0;I<Length;++I)
        {
            const FIntPoint P(X+I*DX,Y+I*DY);
            if(P.X<1 || P.X>=W-1 || P.Y<1 || P.Y>=D.Height-1) continue;
            const int K=P.Y*W+P.X;
            if(D.Cells[K]!=1 || !Seen[K] || Keep.Contains(P)) continue;
            if(D.Handmade && D.Zones[K]==DenZone::Bridge) continue;
            // All boss and reinforcement spawn positions stay on the open dais.
            if(FMath::Abs(P.X-D.Boss.X)<=4 && FMath::Abs(P.Y-D.Boss.Y)<=4) continue;
            Changed.Add(K);
        }
        if(Changed.IsEmpty()) return;
        for(int K:Changed) D.Cells[K]=9;
        if(Reachable()!=Remaining-Changed.Num())
        {
            for(int K:Changed) D.Cells[K]=1;
            Reachable();
            return;
        }
        Remaining-=Changed.Num();
    };
    auto Row=[&](int X,int Y,int N){ Run(X,Y,1,0,N); };
    auto Col=[&](int X,int Y,int N){ Run(X,Y,0,1,N); };

    if(D.Handmade)
    {
        // Guardhouse, side vestibules and the covered walk into the cloister.
        Row(4,28,3); Row(9,28,5); Row(4,32,3); Row(9,32,3);
        Col(10,25,3); Col(13,31,5); Row(14,28,4); Row(14,32,4);
        Col(7,16,8); Col(9,37,7);
        // Offset transepts around the fountain. Leave the west/east sightline open.
        for(int X:{21,31}) { Col(X,22,7); Col(X,32,7); }
        for(int Y:{22,38}) { Row(21,Y,4); Row(28,Y,4); }
        Row(23,28,3); Row(27,28,3); Row(23,32,3); Row(27,32,3);
        Col(24,23,3); Col(28,23,3); Col(24,35,3); Col(28,35,3);
        Col(34,22,7); Col(34,32,7);
        // Barrack cells, stockade switchbacks and the supply passage.
        Row(5,8,3); Row(9,8,4); Row(14,9,5); Col(10,12,4);
        Row(19,8,10); Col(37,4,5); Col(37,11,5);
        Row(38,7,5); Row(44,7,5); Col(44,8,2); Col(44,11,4);
        Row(31,12,4); Row(39,12,4); Row(46,11,5);
        // Sunken tomb galleries and the sealed treasury.
        for(int X:{9,15,18}) { Col(X,45,4); Col(X,52,5); }
        Row(10,48,5); Row(11,53,4); Row(20,49,3);
        Row(23,52,5); Row(28,46,5); Col(32,47,3); Col(32,52,4);
        Row(34,49,5); Row(34,53,4); Row(42,51,2); Row(45,53,3);
        // Chasm lookouts, choir stalls and recessed cathedral aisles.
        Row(44,28,2); Row(48,28,2); Row(44,32,2); Row(48,32,2);
        for(int Y:{24,36}) { Row(60,Y,6); Row(67,Y,5); Row(73,Y,5); }
        for(int X:{64,74}) { Col(X,25,4); Col(X,32,4); }
        Row(66,23,2); Row(70,23,3);
    }
    else
    {
        // Each family uses a different rhythm of baffles, rooms and side aisles.
        for(int Id=0;Id<D.Rooms.Num();++Id)
        {
            const auto P=D.Rooms[Id];
            const int X=P.X,Y=P.Y;
            const int S=((Id+FloorIndex)&1)?1:-1;
            switch((Id+Level*2+FloorIndex)%4)
            {
                case 0: // offset transverse screens
                    Row(X-4,Y-2,5); Row(X,Y+2,5);
                    Col(X+2,Y-5,3); Col(X-3,Y+2,3); break;
                case 1: // divided chapel
                    for(int Side:{-2,2}) { Col(X+Side,Y-4,4); Col(X+Side,Y+1,4); }
                    Row(X-1,Y+3*S,3); break;
                case 2: // hooked barricades
                    Row(X-4,Y+2*S,5); Col(X,Y+2*S,3);
                    Row(X,Y-2*S,5); Col(X-3,Y-3,3); break;
                default: // flanking passages
                    for(int Side:{-1,1})
                    {
                        Row(X-4,Y+2*Side,3); Row(X+2,Y+2*Side,3);
                        Col(X+3*Side,Y-1,3);
                    }
                    break;
            }
        }
        for(int S:{-1,1})
        {
            Row(D.Boss.X-6,D.Boss.Y+S*5,5); Row(D.Boss.X+2,D.Boss.Y+S*5,5);
            Col(D.Boss.X+5*S,D.Boss.Y-4,3); Col(D.Boss.X+5*S,D.Boss.Y+2,3);
        }
    }
}
