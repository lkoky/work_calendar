-- 工作日历数据库建表脚本

-- 创建工作任务表
CREATE TABLE IF NOT EXISTS work_tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL, -- 日期，格式：YYYY-MM-DD
    part TEXT NOT NULL, -- 上午/下午，值为 'morning' 或 'afternoon'
    task_content TEXT, -- 任务内容
    task_type TEXT, -- 任务类型：'completed'（完成内容）或 'planned'（预计任务）
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引以提高查询性能
CREATE INDEX IF NOT EXISTS idx_work_tasks_date ON work_tasks(date);
CREATE INDEX IF NOT EXISTS idx_work_tasks_date_part ON work_tasks(date, part);

-- 创建周汇总表
CREATE TABLE IF NOT EXISTS week_summaries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    week_end_date TEXT NOT NULL UNIQUE, -- 周结束日期（周日），格式：YYYY-MM-DD
    summary_content TEXT, -- 汇总内容
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建周汇总表索引
CREATE INDEX IF NOT EXISTS idx_week_summaries_week_end_date ON week_summaries(week_end_date);

-- 创建法定节假日表
CREATE TABLE IF NOT EXISTS holidays (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    year INTEGER NOT NULL, -- 节假日所属年份
    day TEXT NOT NULL UNIQUE, -- 节假日日期，格式：YYYY-MM-DD
    holiday_code TEXT NOT NULL, -- YD/CJ/QMJ/LDJ/DWJ/ZQJ/GQJ
    holiday_code_text TEXT NOT NULL, -- 节日中文名称
    holiday_seq INTEGER NOT NULL DEFAULT 1, -- 同一节日内按日期排序的序号
    workday TEXT NOT NULL DEFAULT '', -- 调休上班日期，无调休则为空字符串
    status INTEGER NOT NULL DEFAULT 1, -- 1 启用，0 停用
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_holidays_year ON holidays(year);
CREATE INDEX IF NOT EXISTS idx_holidays_workday ON holidays(workday);

-- 创建日期状态表，保存工作日、补班、请假、休息、节假日、加班状态
CREATE TABLE IF NOT EXISTS day_statuses (
    date TEXT PRIMARY KEY, -- 日期，格式：YYYY-MM-DD
    status TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建应用设置表，保存访问密码 PIN 等键值配置
CREATE TABLE IF NOT EXISTS app_settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
