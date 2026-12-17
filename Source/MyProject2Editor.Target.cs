using UnrealBuildTool;
public class MyProject2EditorTarget : TargetRules {
  public MyProject2EditorTarget(TargetInfo Target) : base(Target) {
    Type = TargetType.Editor;
    DefaultBuildSettings = BuildSettingsVersion.V5;
    IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_5;
    ExtraModuleNames.Add("MyProject2");
  }
}
