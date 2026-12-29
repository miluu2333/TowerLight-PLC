# 用 6.55 原生导出的独立样本生成另一个文件。不连接控制器，不改原工程或样本。
[CmdletBinding()]
param([string] $Sample = (Join-Path $PSScriptRoot 'sample.mdb'))
$ErrorActionPreference = 'Stop'
if ([IntPtr]::Size -ne 4) {
    $shell32 = Join-Path $env:SystemRoot 'SysWOW64\WindowsPowerShell\v1.0\powershell.exe'
    if (-not (Test-Path -LiteralPath $shell32)) { throw '未找到 32 位 Windows PowerShell。可使用同目录 CSV 手工录入。' }
    & $shell32 -NoProfile -File $PSCommandPath -Sample $Sample
    exit $LASTEXITCODE
}
if (-not (Test-Path -LiteralPath $Sample -PathType Leaf)) {throw '找不到 sample.mdb，请先按说明导出 StartReq、Running 和 BeatNo 三个变量。'}
$inputFile = (Get-Item -LiteralPath $Sample).FullName
if ([IO.Path]::GetExtension($inputFile) -ne '.mdb' -or $inputFile.Contains(';')) {throw '只接受文件名不含分号的本地 .mdb 样本。'}
$outputFile = Join-Path ([IO.Path]::GetDirectoryName($inputFile)) 'Tower_17.mdb'
if (Test-Path -LiteralPath $outputFile) {throw 'Tower_17.mdb 已存在。请用新目录处理下一份样本，避免覆盖。'}
$points = @(
    @('StopReq','M101.0','StartReq','启动停止中优先执行停止'),
    @('StopOK','M102.1','Running','常闭回路通断'),
    @('HL1','Q0.0','Running','中心'),
    @('HL2','Q0.1','Running','内环左上'),
    @('HL3','Q0.2','Running','内环右上'),
    @('HL4','Q0.3','Running','内环右下'),
    @('HL5','Q0.4','Running','内环左下'),
    @('HL6','Q0.5','Running','外环上'),
    @('HL7','Q0.6','Running','外环右'),
    @('HL8','Q0.7','Running','外环下'),
    @('HL9','Q1.0','Running','外环左'),
    @('HL10','Q1.1','Running','塔杆上'),
    @('HL11','Q8.0','Running','塔杆中'),
    @('HL12','Q8.1','Running','塔杆下')
)
function Get-TowerScalar([string]$Sql) {
    $r = $db.Execute($Sql)
    try { return $r.Fields.Item(0).Value } finally { $r.Close() }
}
function Test-TowerTag([string]$Tab,[string]$Tag,[string]$Reg,[string]$Type) {
    $num = Get-TowerScalar "SELECT Count(*) FROM [$Tab] WHERE [VarName]='$Tag' AND [RegisterName]='$Reg' AND [DataType]='$Type'"
    if ($num -ne 1) {throw "校验未通过。请确认 $Tag 的寄存器为 $Reg、类型为 $Type，并检查导出项。"}
}
$db = New-Object -ComObject ADODB.Connection
try {
    $db.Mode = 1
    $db.Open("Provider=Microsoft.Jet.OLEDB.4.0;Data Source=$inputFile;")
    foreach ($name in @('IO实型','IO字符串','内存离散','内存整型','内存实型','内存字符串')) {
        if ((Get-TowerScalar "SELECT Count(*) FROM [$name]") -ne 0) {throw '样本只应含要求的三个变量。'}
    }
    if ((Get-TowerScalar 'SELECT Count(*) FROM [IO离散]') -ne 2 -or (Get-TowerScalar 'SELECT Count(*) FROM [IO整型]') -ne 1) {throw '样本需恰好 2 个 IO 离散和 1 个 IO 整型变量。'}
    Test-TowerTag 'IO离散' 'StartReq' 'M100.0' 'BIT'
    Test-TowerTag 'IO离散' 'Running' 'M102.0' 'BIT'
    Test-TowerTag 'IO整型' 'BeatNo' 'M104' 'SHORT'
    $dev = [string](Get-TowerScalar "SELECT [DeviceName] FROM [IO离散] WHERE [VarName]='StartReq'")
    if ([string]::IsNullOrWhiteSpace($dev) -or $dev -ne (Get-TowerScalar "SELECT [DeviceName] FROM [IO离散] WHERE [VarName]='Running'") -or $dev -ne (Get-TowerScalar 'SELECT [DeviceName] FROM [IO整型]')){throw '三个变量需绑定同一台 PLC 设备。'}
    $rw=Get-TowerScalar "SELECT [RWAttribute] FROM [IO离散] WHERE [VarName]='StartReq'"
    $ro=Get-TowerScalar "SELECT [RWAttribute] FROM [IO离散] WHERE [VarName]='Running'"
    if ($rw -ne '读写' -or $ro -ne '只读' -or (Get-TowerScalar 'SELECT [RWAttribute] FROM [IO整型]') -ne '只读'){throw '请将 StartReq 设为读写，Running 和 BeatNo 设为只读。若本版使用其他属性编码，请按 CSV 手填。'}
    $schema=$db.Execute('SELECT * FROM [IO离散] WHERE 1=0')
    $names=@(foreach ($z in $schema.Fields) {if($z.Name -ne 'VarNo'){ if ($z.Name -notmatch '^[A-Za-z0-9_]+$'){throw '样本字段类型不符。'}; "[$($z.Name)]" }})
    $schema.Close()
    $db.Close()
    [IO.File]::Copy($inputFile,$outputFile,$false)
    $db.Mode=3
    $db.Open("Provider=Microsoft.Jet.OLEDB.4.0;Data Source=$outputFile;")
    [void]$db.BeginTrans()
    try {
        foreach ($point in $points) {
            $tag,$reg,$from,$comment=$point
            $expr=foreach ($field in $names){
                if ($field -eq '[VarName]') { "'$tag'" }
                elseif ($field -eq '[RegisterName]') { "'$reg'" }
                elseif ($field -eq '[Comment]') { "'$comment'" }
                else { $field }
            }
            $cmd="INSERT INTO [IO离散] ("+($names -join ',')+") SELECT "+($expr -join ',')+" FROM [IO离散] WHERE [VarName]='$from'"
            [void]$db.Execute($cmd)
            Test-TowerTag 'IO离散' $tag $reg 'BIT'
        }
        if ((Get-TowerScalar 'SELECT Count(*) FROM [IO离散]') -ne 16){throw '离散变量数不为 16。'}
        [void]$db.CommitTrans()
    } catch { [void]$db.RollbackTrans(); throw }
    $db.Close()
    $db.Mode=1
    $db.Open("Provider=Microsoft.Jet.OLEDB.4.0;Data Source=$outputFile;")
    foreach ($point in $points) {
        Test-TowerTag 'IO离散' $point[0] $point[1] 'BIT'
    }
    Test-TowerTag 'IO整型' 'BeatNo' 'M104' 'SHORT'
    Write-Output "已生成 $outputFile。16 个离散量和 1 个整型量。请在新建工程中导入，不替换重名项，并逐项复核。"
} finally {
    if ($db.State -eq 1){ $db.Close() }
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($db)
}

