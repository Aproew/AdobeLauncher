; Adobe Launcher 安装程序脚本
; 使用 Inno Setup 6.x 编译
; 编译命令: "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer.iss
;
; 注意：编译前请确保已运行 build.bat 生成主程序文件
; 主程序文件应位于: dist\AdobeLauncher\AdobeLauncher.exe

#define MyAppName "Adobe Launcher"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Adobe Launcher Team"
#define MyAppURL "https://github.com/Aproew/AdobeLauncher"
#define MyAppExeName "AdobeLauncher.exe"

[Setup]
; 基本信息
AppId={{A1B2C3D4-E5F6-7890-ABCD-EF1234567890}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}

; 默认安装目录
DefaultDirName={autopf}\{#MyAppName}
DisableProgramGroupPage=yes

; 输出设置
OutputDir=dist\installer
OutputBaseFilename=AdobeLauncher-Setup-{#MyAppVersion}

; 压缩设置
Compression=lzma2
SolidCompression=yes

; 界面设置
WizardStyle=modern
SetupIconFile=resources\icons\icon.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName}

; 权限设置
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog

; 版本信息
VersionInfoCompany={#MyAppPublisher}
VersionInfoDescription={#MyAppName} 安装程序
VersionInfoProductName={#MyAppName}
VersionInfoProductVersion={#MyAppVersion}
VersionInfoVersion={#MyAppVersion}

; 支持的操作系统
MinVersion=6.1sp1
ArchitecturesInstallIn64BitMode=x64

; 安装程序图标和横幅
; SetupIconFile 已在上面的界面设置中定义

[Languages]
Name: "chinesesimplified"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
; 主程序文件
Source: "dist\AdobeLauncher\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

; _internal 目录（PyInstaller 依赖）
Source: "dist\AdobeLauncher\_internal\*"; DestDir: "{app}\_internal"; Flags: ignoreversion recursesubdirs createallsubdirs

; 资源文件（如果存在）
Source: "dist\AdobeLauncher\_internal\resources\*"; DestDir: "{app}\resources"; Flags: ignoreversion recursesubdirs createallsubdirs; Check: CheckResourcesDir

; 备用资源文件路径（如果资源在根目录）
Source: "dist\AdobeLauncher\_internal\resources\*"; DestDir: "{app}\resources"; Flags: ignoreversion recursesubdirs createallsubdirs; Check: CheckResourcesDirRoot

[Icons]
; 开始菜单快捷方式
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"

; 桌面快捷方式
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
; 安装完成后可选运行
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; 卸载时删除的文件和目录
Type: filesandordirs; Name: "{app}"

[Registry]
; 注册表设置（卸载时自动删除）
Root: HKCU; Subkey: "Software\{#MyAppName}"; Flags: uninsdeletekey

[Code]
// 检查目录是否存在（使用内置函数，无需自定义实现）

// 检查 _internal 资源目录是否存在
function CheckResourcesDir: Boolean;
begin
  Result := DirExists(ExpandConstant('{src}\dist\AdobeLauncher\_internal\resources'));
end;

// 检查根目录资源是否存在
function CheckResourcesDirRoot: Boolean;
begin
  Result := DirExists(ExpandConstant('{src}\dist\AdobeLauncher\resources'));
end;

// 安装前检查
function InitializeSetup(): Boolean;
begin
  // 检查是否已运行
  if CheckForMutexes('AdobeLauncher_Mutex') then
  begin
    MsgBox('Adobe Launcher 正在运行，请先关闭程序后再安装。', mbError, MB_OK);
    Result := false;
  end
  else
  begin
    Result := true;
  end;
end;

// 卸载前检查
function InitializeUninstall(): Boolean;
begin
  Result := MsgBox('确定要卸载 {#MyAppName} 吗？', mbConfirmation, MB_YESNO) = IDYES;
end;

// 卸载完成后清理
procedure DeinitializeUninstall();
begin
  // 可选：询问用户是否删除缓存数据
  // 注意：这里不要自动删除，应该询问用户
end;
