; Adobe Launcher 瀹夎绋嬪簭鑴氭湰
; 浣跨敤 Inno Setup 6.x 缂栬瘧
; 缂栬瘧鍛戒护: "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer.iss
;
; 娉ㄦ剰锛氱紪璇戝墠璇风‘淇濆凡杩愯 build.bat 鐢熸垚涓荤▼搴忔枃浠?; 涓荤▼搴忔枃浠跺簲浣嶄簬: dist\AdobeLauncher\AdobeLauncher.exe

#define MyAppName "Adobe Launcher"
#define MyAppVersion "1.1.0"
#define MyAppPublisher "Adobe Launcher Team"
#define MyAppURL "https://github.com/Aproew/AdobeLauncher"
#define MyAppExeName "AdobeLauncher.exe"

[Setup]
; 鍩烘湰淇℃伅
AppId={{A1B2C3D4-E5F6-7890-ABCD-EF1234567890}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}

; 榛樿瀹夎鐩綍
DefaultDirName={autopf}\{#MyAppName}
DisableProgramGroupPage=yes

; 杈撳嚭璁剧疆
OutputDir=dist\installer
OutputBaseFilename=AdobeLauncher-Setup-{#MyAppVersion}

; 鍘嬬缉璁剧疆
Compression=lzma2
SolidCompression=yes

; 鐣岄潰璁剧疆
WizardStyle=modern
SetupIconFile=resources\icons\icon.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName}

; 鏉冮檺璁剧疆
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog

; 鐗堟湰淇℃伅
VersionInfoCompany={#MyAppPublisher}
VersionInfoDescription={#MyAppName} 瀹夎绋嬪簭
VersionInfoProductName={#MyAppName}
VersionInfoProductVersion={#MyAppVersion}
VersionInfoVersion={#MyAppVersion}

; 鏀寔鐨勬搷浣滅郴缁?MinVersion=6.1sp1
ArchitecturesInstallIn64BitMode=x64

; 瀹夎绋嬪簭鍥炬爣鍜屾í骞?; SetupIconFile 宸插湪涓婇潰鐨勭晫闈㈣缃腑瀹氫箟

[Languages]
Name: "chinesesimplified"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
; 涓荤▼搴忔枃浠?Source: "dist\AdobeLauncher\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

; _internal 鐩綍锛圥yInstaller 渚濊禆锛?Source: "dist\AdobeLauncher\_internal\*"; DestDir: "{app}\_internal"; Flags: ignoreversion recursesubdirs createallsubdirs

; 璧勬簮鏂囦欢锛堝鏋滃瓨鍦級
Source: "dist\AdobeLauncher\_internal\resources\*"; DestDir: "{app}\resources"; Flags: ignoreversion recursesubdirs createallsubdirs; Check: CheckResourcesDir

; 澶囩敤璧勬簮鏂囦欢璺緞锛堝鏋滆祫婧愬湪鏍圭洰褰曪級
Source: "dist\AdobeLauncher\_internal\resources\*"; DestDir: "{app}\resources"; Flags: ignoreversion recursesubdirs createallsubdirs; Check: CheckResourcesDirRoot

[Icons]
; 寮€濮嬭彍鍗曞揩鎹锋柟寮?Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"

; 妗岄潰蹇嵎鏂瑰紡
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
; 瀹夎瀹屾垚鍚庡彲閫夎繍琛?Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; 鍗歌浇鏃跺垹闄ょ殑鏂囦欢鍜岀洰褰?Type: filesandordirs; Name: "{app}"

[Registry]
; 娉ㄥ唽琛ㄨ缃紙鍗歌浇鏃惰嚜鍔ㄥ垹闄わ級
Root: HKCU; Subkey: "Software\{#MyAppName}"; Flags: uninsdeletekey

[Code]
// 妫€鏌ョ洰褰曟槸鍚﹀瓨鍦紙浣跨敤鍐呯疆鍑芥暟锛屾棤闇€鑷畾涔夊疄鐜帮級

// 妫€鏌?_internal 璧勬簮鐩綍鏄惁瀛樺湪
function CheckResourcesDir: Boolean;
begin
  Result := DirExists(ExpandConstant('{src}\dist\AdobeLauncher\_internal\resources'));
end;

// 妫€鏌ユ牴鐩綍璧勬簮鏄惁瀛樺湪
function CheckResourcesDirRoot: Boolean;
begin
  Result := DirExists(ExpandConstant('{src}\dist\AdobeLauncher\resources'));
end;

// 瀹夎鍓嶆鏌?function InitializeSetup(): Boolean;
begin
  // 妫€鏌ユ槸鍚﹀凡杩愯
  if CheckForMutexes('AdobeLauncher_Mutex') then
  begin
    MsgBox('Adobe Launcher 姝ｅ湪杩愯锛岃鍏堝叧闂▼搴忓悗鍐嶅畨瑁呫€?, mbError, MB_OK);
    Result := false;
  end
  else
  begin
    Result := true;
  end;
end;

// 鍗歌浇鍓嶆鏌?function InitializeUninstall(): Boolean;
begin
  Result := MsgBox('纭畾瑕佸嵏杞?{#MyAppName} 鍚楋紵', mbConfirmation, MB_YESNO) = IDYES;
end;

// 鍗歌浇瀹屾垚鍚庢竻鐞?procedure DeinitializeUninstall();
begin
  // 鍙€夛細璇㈤棶鐢ㄦ埛鏄惁鍒犻櫎缂撳瓨鏁版嵁
  // 娉ㄦ剰锛氳繖閲屼笉瑕佽嚜鍔ㄥ垹闄わ紝搴旇璇㈤棶鐢ㄦ埛
end;

