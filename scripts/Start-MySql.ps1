param([string]$Installation)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
if (!$Installation) { $Installation = Join-Path $root '.local/mysql-8.4.10-winx64' }
$server = Join-Path $Installation 'bin/mysqld.exe'
$data = Join-Path $root '.local/mysql-data'
if (!(Test-Path -LiteralPath $server)) { throw 'Supply the directory of the MySQL 8.4 ZIP installation.' }
if (!(Test-Path -LiteralPath (Join-Path $data 'mysql'))) { throw 'Initialize the project MySQL data directory first.' }
& $server '--no-defaults' "--datadir=$data" '--bind-address=127.0.0.1' '--mysqlx=OFF' '--port=3306' '--innodb-buffer-pool-size=64M' '--console'
if ($LASTEXITCODE) { throw "MySQL exited with code $LASTEXITCODE." }
