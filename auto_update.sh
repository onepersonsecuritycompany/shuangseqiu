#!/bin/bash
# 双色球数据自动更新脚本
# 每周二、四、日晚 22:00 执行

set -e

# 项目目录
PROJECT_DIR="/workspace/projects/workspace/shuangseqiu"
CSV_FILE="$PROJECT_DIR/shuangseqiu_history_infomation.csv"
LOG_FILE="$PROJECT_DIR/update.log"

# 记录开始时间
echo "[$(date '+%Y-%m-%d %H:%M:%S')] Starting update..." >> "$LOG_FILE"

# 进入项目目录
cd "$PROJECT_DIR"

# 确保在正确的分支上
git checkout main 2>/dev/null || git checkout master 2>/dev/null || echo "Using current branch"

# 拉取最新代码（避免冲突）
git pull origin $(git branch --show-current) 2>/dev/null || echo "No remote changes or not on main branch"

# 运行 Python 脚本更新数据
if python3 update_shuangseqiu.py >> "$LOG_FILE" 2>&1; then
    UPDATE_RESULT=$?
else
    UPDATE_RESULT=$?
fi

# 检查是否有新数据
if [ $UPDATE_RESULT -eq 0 ]; then
    # 检查是否有文件变更
    if git diff --quiet "$CSV_FILE" 2>/dev/null; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] No changes detected." >> "$LOG_FILE"
        exit 0
    fi
    
    # 检查文件是否存在且不为空
    if [ ! -f "$CSV_FILE" ]; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] CSV file not found." >> "$LOG_FILE"
        exit 1
    fi
    
    # 配置 git（如果未配置）
    if ! git config user.email >/dev/null 2>&1; then
        git config user.email "auto-update@shuangseqiu.bot"
    fi
    if ! git config user.name >/dev/null 2>&1; then
        git config user.name "Shuangseqiu Bot"
    fi
    
    # 添加变更
    git add "$CSV_FILE"
    
    # 提交
    COMMIT_MSG="Update shuangseqiu data - $(date '+%Y-%m-%d %H:%M:%S')"
    git commit -m "$COMMIT_MSG" >> "$LOG_FILE" 2>&1
    
    # 推送到 GitHub
    git push origin $(git branch --show-current) >> "$LOG_FILE" 2>&1
    
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Update committed and pushed successfully!" >> "$LOG_FILE"
else
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Update script returned no new data or error." >> "$LOG_FILE"
fi

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Finished." >> "$LOG_FILE"
echo "---" >> "$LOG_FILE"
