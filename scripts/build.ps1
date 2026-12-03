$ErrorActionPreference = "Stop"
dotnet publish src/LocalAIStudio.GUI/LocalAIStudio.GUI.csproj `
  -c Release `
  -r win-x64 `
  --self-contained true `
  -p:PublishSingleFile=true `
  -p:IncludeNativeLibrariesForSelfExtract=true
