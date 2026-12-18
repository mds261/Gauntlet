// Development-only input regression. BeginPlay routes all saves to a test slot.
static int Frame=0, Failures=0;
++Frame;
Delta=1.f/30;
TestPress=FKey();
auto Verify=[&](bool Ok,const TCHAR* Label){ if(!Ok){ ++Failures; UE_LOG(LogTemp,Error,TEXT("REGRESSION %d %s"),Frame,Label); }};
auto Capture=[&](const TCHAR* Name){FScreenshotRequest::RequestScreenshot(FPaths::Combine(FPaths::ProjectSavedDir(),Name),false,false);};
if(Frame==1){Checkpoints.Init(0,3);Checkpoints[0]=2;Relics=1;Save();}
if(Frame==3)TestPress=EKeys::Enter;
if(Frame==5){Verify(InHall && Checkpoints[0]==2 && Relics==1,TEXT("continue"));LoadStage(0,true);}
if(Frame==7 || Frame==15) TestPress=EKeys::N;
if(Frame==9){Verify(ConfirmNew,TEXT("prompt"));Capture(TEXT("Confirm.png"));TestPress=EKeys::Enter;}
if(Frame==10)TestPress=EKeys::Escape;
if(Frame==12){auto* Disk=Cast<UDenRunSave>(UGameplayStatics::LoadGameFromSlot(SaveSlot,0));Verify(!ConfirmNew && Screen==0 && Disk && Disk->Checkpoints[0]==2 && Disk->Relics==1,TEXT("cancel preserves save"));}
if(Frame==17)TestPress=EKeys::Y;
if(Frame==19){Verify(InHall && !Relics && Checkpoints[0]==0,TEXT("confirmed new game"));LoadStage(0,false);Invulnerable=90;HeroPosition=Nests[0].Center+FVector(0,330,0);UpdateCamera(0,true);}
if(Frame==25)DamageNest(Nests[0],9999);
if(Frame==95){Verify(!Nests[0].Heart->IsVisible() && !Nests[0].Falling && Falls.IsEmpty(),TEXT("collapse"));Capture(TEXT("Spent.png"));}
if(Frame==96){HeroPosition=Center(Layout->FirstPack); Fallen=2; int Before=Foes.Num();
    for(int I=0;I<40;++I) Rally(.15f);
    Verify(Reinforcements==0 && Foes.Num()==Before+3,TEXT("second wave"));
    for(int I=Before;I<Foes.Num();++I) Verify(CanStand(Foes[I].Position,50),TEXT("wave spawn"));}
if(Frame==97){
    HeroPosition=Center(Layout->VaultEntry);
    StrikeAim=(Center(Layout->VaultDoor)-HeroPosition).GetSafeNormal2D();
    BreakSeam();Verify(IsWalkable(Layout->VaultDoor),TEXT("break prison lock"));
}
if(Frame>=99 && Frame<369)
{
    const int Id=(Frame-99)/90, K=(Frame-99)%90;
    if(K==0){
        Checkpoints[Id]=4;LoadStage(Id,false);GateOpen=true;Invulnerable=30;
        HeroPosition=Center(Layout->Boss)+FVector(0,405,0);UpdateCamera(0,true);
        for(auto& E:Foes) if(E.Type==3){E.Pattern=Id==0?0:1;E.Phase=E.Recovery=0;E.Alert=true;}
    }
    if(K==15)Verify(!Fields.IsEmpty(),TEXT("guardian warning"));
    if(K==44){Verify(!Fields.IsEmpty() && Fields[0].Visual,TEXT("active field"));Capture(*FString::Printf(TEXT("GuardianTest%d.png"),Id));}
    if(K==65 && Id==0)Verify(!Hatch,TEXT("brood delivered"));
    if(K==80){BossDefeated=true;UpdateFields(.02f);Verify(Fields.IsEmpty(),TEXT("field cleanup"));}
}
if(Frame==369){UE_LOG(LogTemp,Display,TEXT("QA END failures=%d"),Failures);FPlatformMisc::RequestExit(false);return;}
