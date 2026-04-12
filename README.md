# 双色球数据自动更新项目

## 简介

自动从 [中国福彩网](https://www.zhcw.com/kjxx/ssq/) 获取双色球最新开奖数据，并更新到 GitHub 仓库。

## 自动更新规则

- **时间**: 每周二、四、日晚 22:00
- **行为**: 自动抓取最新开奖数据，更新 CSV 文件，提交并推送到 GitHub
- **节假日处理**: 如当日无开奖数据，自动跳过，不报错

## 文件说明

- `shuangseqiu_history_infomation.csv` - 历史开奖数据
- `update_shuangseqiu.py` - 数据抓取脚本
- `auto_update.sh` - 自动更新执行脚本
- `update.log` - 更新日志

## 手动运行

```bash
# 更新数据
python3 update_shuangseqiu.py

# 完整更新流程（包括提交推送）
bash auto_update.sh
```

## 数据来源

- 中国福彩网: https://www.zhcw.com/kjxx/ssq/
