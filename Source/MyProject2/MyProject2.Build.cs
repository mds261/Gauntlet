using UnrealBuildTool;
public class MyProject2 : ModuleRules {
 public MyProject2(ReadOnlyTargetRules Target) : base(Target) {
  RuntimeDependencies.Add("$(ProjectDir)/Binaries/Win64/jolt_drop.dll", StagedFileType.NonUFS);
  PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
  PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore", "AssetRegistry" });
        PrivateDependencyModuleNames.AddRange(new string[] { "MeshDescription", "StaticMeshDescription", "SlateCore", "RenderCore", "RHI" });
 }
}
