# 归档说明 · 旧备份脚本（2026-12-05）

## 为什么归档

这 5 个脚本的备份目标是 C:\B166ER-Backup（C 盘），而 2026-07 起备份目标已改道 D 盘：

- toolbox/backup_weekly.ps1、weekly_backup.py、full_machine_v2.py
- toolbox/cron_local_backup.py（活脚本，目标 D:\B166ER-Backup\weekly）

这 5 个是改道前后的临时版本。经核查，它们不会自动运行：

- 注册表 Run 启动项：无引用
- 启动文件夹：无引用（仅 OpenViking.bat）
- Windows 计划任务：动作中无引用
- OpenClaw 自动化任务：7 个任务中无备份类

留在 toolbox 根目录属于「一次性脚本不得停在根目录」的违例，也是下次误触的隐患。

## 相关处置

C:\B166ER-Backup（39.61 GB / 513,442 文件）已于 2026-12-05 整体迁至：

    D:\_备份归档\B166ER-Backup_2026-09-08\

## 如需恢复

脚本本体在此目录，内容未改动。若要复活某个脚本，先把写入目标改成 D 盘，再移回 toolbox。
