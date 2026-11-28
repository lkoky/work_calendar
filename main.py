#!/usr/bin/env python3
"""
后端API服务
使用FastAPI框架实现任务的增删改查接口
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import os
import hashlib
import datetime
from pydantic import BaseModel
from typing import List, Optional

# 创建FastAPI应用
app = FastAPI(
    title="工作日历API",
    description="工作日历后端API服务",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该设置具体的前端地址
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 数据库连接
DB_PATH = os.path.join(os.path.dirname(__file__), 'work_calendar.db')

# 法定节假日编码与名称，导入时可通过任意一项自动补齐另一项
HOLIDAY_TYPES = {
    'YD': '元旦',
    'CJ': '春节',
    'QMJ': '清明节',
    'LDJ': '劳动节',
    'DWJ': '端午节',
    'ZQJ': '中秋节',
    'GQJ': '国庆节',
}
HOLIDAY_NAME_TO_CODE = {name: code for code, name in HOLIDAY_TYPES.items()}
DAY_STATUS_VALUES = {'workday', 'makeup', 'leave', 'rest', 'holiday', 'overtime'}

def get_db():
    """
    获取数据库连接
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # 使返回的结果可以通过列名访问
    return conn

def init_db():
    """
    初始化数据库表
    """
    conn = get_db()
    try:
        cursor = conn.cursor()
        
        # 创建任务表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS work_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                part TEXT NOT NULL,
                task_content TEXT,
                task_type TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 创建周汇总表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS week_summaries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                week_end_date TEXT NOT NULL UNIQUE,
                summary_content TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 创建法定节假日表，一天只配置一个节日，调休日期保存为关联日期
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS holidays (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                year INTEGER NOT NULL,
                day TEXT NOT NULL UNIQUE,
                holiday_code TEXT NOT NULL,
                holiday_code_text TEXT NOT NULL,
                holiday_seq INTEGER NOT NULL DEFAULT 1,
                workday TEXT NOT NULL DEFAULT '',
                status INTEGER NOT NULL DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_holidays_year ON holidays(year)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_holidays_workday ON holidays(workday)")

        # 创建日期状态表，仅保存用户在默认日历规则上做出的状态选择
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS day_statuses (
                date TEXT PRIMARY KEY,
                status TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 创建应用设置表，用于保存访问密码 PIN 等键值配置
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS app_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)
        
        conn.commit()
    finally:
        conn.close()

# 初始化数据库
init_db()

# 数据模型
class TaskBase(BaseModel):
    """
    任务基础模型
    """
    date: str
    part: str
    task_content: Optional[str] = None
    task_type: Optional[str] = None

class TaskCreate(TaskBase):
    """
    创建任务模型
    """
    pass

class TaskUpdate(BaseModel):
    """
    更新任务模型
    """
    task_content: Optional[str] = None
    task_type: Optional[str] = None

class Task(TaskBase):
    """
    任务响应模型
    """
    id: int
    created_at: str
    updated_at: str
    
    class Config:
        from_attributes = True

# 周汇总数据模型
class WeekSummaryBase(BaseModel):
    """
    周汇总基础模型
    """
    week_end_date: str
    summary_content: Optional[str] = None

class WeekSummaryUpdate(BaseModel):
    """
    周汇总更新模型
    """
    summary_content: Optional[str] = None

class WeekSummary(WeekSummaryBase):
    """
    周汇总响应模型
    """
    id: int
    created_at: str
    updated_at: str
    
    class Config:
        from_attributes = True

# 节假日数据模型，保留与导入模板一致的驼峰字段名
class HolidayBase(BaseModel):
    """
    节假日导入及保存模型
    """
    year: int
    day: str
    holidayCode: Optional[str] = None
    holidayCodeText: Optional[str] = None
    holidaySeq: Optional[int] = None
    workday: Optional[str] = ''
    status: Optional[int] = 1

class Holiday(HolidayBase):
    """
    节假日响应模型
    """
    holidayId: int
    holidayCode: str
    holidayCodeText: str
    holidaySeq: int
    workday: str
    status: int

class DayStatus(BaseModel):
    """
    单日状态保存模型
    """
    date: str
    status: str


class PinPayload(BaseModel):
    """
    访问密码 PIN 请求模型
    """
    pin: str


class PinChangePayload(BaseModel):
    """
    修改访问密码 PIN 请求模型
    """
    old_pin: str
    new_pin: str


def hash_pin(pin: str, salt: str) -> str:
    """
    使用盐值对 PIN 做 SHA-256 哈希，避免明文存储
    """
    return hashlib.sha256((salt + pin).encode('utf-8')).hexdigest()


def get_setting(key: str, default: Optional[str] = None) -> Optional[str]:
    """
    读取应用设置中的指定键值
    """
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM app_settings WHERE key = ?", (key,))
        row = cursor.fetchone()
        return row['value'] if row else default
    finally:
        conn.close()


def set_setting(key: str, value: str) -> None:
    """
    写入或更新应用设置中的指定键值
    """
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO app_settings (key, value) VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            (key, value)
        )
        conn.commit()
    finally:
        conn.close()


def validate_pin(pin: str) -> str:
    """
    校验访问密码必须为 4~6 位数字
    """
    if not pin or not pin.isdigit() or not (4 <= len(pin) <= 6):
        raise HTTPException(status_code=400, detail='PIN 必须是 4~6 位数字')
    return pin


def validate_date_string(value: str, field_name: str) -> str:
    """
    校验日期必须为有效的 YYYY-MM-DD 格式
    """
    try:
        parsed = datetime.datetime.strptime(value, '%Y-%m-%d')
    except (ValueError, TypeError):
        raise HTTPException(status_code=400, detail=f'{field_name}必须是有效的 YYYY-MM-DD 日期')
    if parsed.strftime('%Y-%m-%d') != value:
        raise HTTPException(status_code=400, detail=f'{field_name}必须是有效的 YYYY-MM-DD 日期')
    return value


def normalize_holiday(holiday: HolidayBase) -> dict:
    """
    校验节假日并通过编码或中文名称自动补齐完整枚举信息
    """
    day = validate_date_string(holiday.day, 'day')
    parsed_day = datetime.datetime.strptime(day, '%Y-%m-%d')
    if holiday.year != parsed_day.year:
        raise HTTPException(status_code=400, detail=f'{day} 的 year 必须与日期年份一致')

    code = (holiday.holidayCode or '').strip().upper()
    name = (holiday.holidayCodeText or '').strip()
    code_from_name = HOLIDAY_NAME_TO_CODE.get(name)
    name_from_code = HOLIDAY_TYPES.get(code)

    if code and not name_from_code:
        raise HTTPException(status_code=400, detail=f'{day} 的 holidayCode 不受支持：{code}')
    if name and not code_from_name:
        raise HTTPException(status_code=400, detail=f'{day} 的 holidayCodeText 不受支持：{name}')
    if not code and not name:
        raise HTTPException(status_code=400, detail=f'{day} 必须填写 holidayCode 或 holidayCodeText')
    if code and name and code != code_from_name:
        raise HTTPException(status_code=400, detail=f'{day} 的节日编码与中文名称不匹配')

    normalized_code = code or code_from_name
    normalized_name = name or name_from_code
    workday = (holiday.workday or '').strip()
    if workday:
        validate_date_string(workday, 'workday')
    status = 1 if holiday.status is None else holiday.status
    if status not in (0, 1):
        raise HTTPException(status_code=400, detail=f'{day} 的 status 只能为 0 或 1')

    return {
        'year': holiday.year,
        'day': day,
        'holiday_code': normalized_code,
        'holiday_code_text': normalized_name,
        'holiday_seq': holiday.holidaySeq or 1,
        'workday': workday,
        'status': status,
    }


def holiday_row_to_dict(row: sqlite3.Row) -> dict:
    """
    将数据库节假日行转换为导入模板对应的驼峰字段
    """
    return {
        'holidayId': row['id'],
        'year': row['year'],
        'day': row['day'],
        'holidayCode': row['holiday_code'],
        'holidayCodeText': row['holiday_code_text'],
        'holidaySeq': row['holiday_seq'],
        'workday': row['workday'],
        'status': row['status'],
    }


def resequence_holidays(cursor: sqlite3.Cursor, years: set):
    """
    按年份、节日和日期重新生成从 1 开始的连续序号
    """
    for year in years:
        cursor.execute(
            "SELECT id, holiday_code FROM holidays WHERE year = ? ORDER BY holiday_code, day, id",
            (year,)
        )
        sequences = {}
        for row in cursor.fetchall():
            code = row['holiday_code']
            sequences[code] = sequences.get(code, 0) + 1
            cursor.execute(
                "UPDATE holidays SET holiday_seq = ? WHERE id = ?",
                (sequences[code], row['id'])
            )

# API接口
@app.get("/api/tasks", response_model=List[Task])
def get_tasks():
    """
    获取所有任务
    """
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM work_tasks ORDER BY date, part")
        tasks = cursor.fetchall()
        return [dict(task) for task in tasks]
    finally:
        conn.close()

@app.get("/api/tasks/{date}", response_model=List[Task])
def get_tasks_by_date(date: str):
    """
    按日期获取任务
    """
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM work_tasks WHERE date = ? ORDER BY part", (date,))
        tasks = cursor.fetchall()
        return [dict(task) for task in tasks]
    finally:
        conn.close()

@app.post("/api/tasks", response_model=Task)
def create_task(task: TaskCreate):
    """
    创建任务
    """
    conn = get_db()
    try:
        cursor = conn.cursor()
        # 检查是否已存在相同日期和时间段的任务
        cursor.execute(
            "SELECT id FROM work_tasks WHERE date = ? AND part = ?",
            (task.date, task.part)
        )
        existing_task = cursor.fetchone()
        
        if existing_task:
            # 更新现有任务
            cursor.execute(
                """
                UPDATE work_tasks 
                SET task_content = ?, task_type = ?, updated_at = CURRENT_TIMESTAMP 
                WHERE id = ?
                """,
                (task.task_content, task.task_type, existing_task["id"])
            )
            task_id = existing_task["id"]
        else:
            # 创建新任务
            cursor.execute(
                """
                INSERT INTO work_tasks (date, part, task_content, task_type) 
                VALUES (?, ?, ?, ?)
                """,
                (task.date, task.part, task.task_content, task.task_type)
            )
            task_id = cursor.lastrowid

        # 迁移清理：保存 morning 时，自动删除同日期的 afternoon 残留记录
        # 新设计不再区分上午/下午，统一存一条 morning 记录
        if task.part == 'morning':
            cursor.execute(
                "DELETE FROM work_tasks WHERE date = ? AND part = 'afternoon'",
                (task.date,)
            )
        
        conn.commit()
        
        # 查询并返回创建/更新的任务
        cursor.execute("SELECT * FROM work_tasks WHERE id = ?", (task_id,))
        created_task = cursor.fetchone()
        return dict(created_task)
    finally:
        conn.close()

@app.put("/api/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task: TaskUpdate):
    """
    更新任务
    """
    conn = get_db()
    try:
        cursor = conn.cursor()
        # 检查任务是否存在
        cursor.execute("SELECT id FROM work_tasks WHERE id = ?", (task_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="任务不存在")
        
        # 更新任务
        cursor.execute(
            """
            UPDATE work_tasks 
            SET task_content = ?, task_type = ?, updated_at = CURRENT_TIMESTAMP 
            WHERE id = ?
            """,
            (task.task_content, task.task_type, task_id)
        )
        conn.commit()
        
        # 查询并返回更新后的任务
        cursor.execute("SELECT * FROM work_tasks WHERE id = ?", (task_id,))
        updated_task = cursor.fetchone()
        return dict(updated_task)
    finally:
        conn.close()

@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: int):
    """
    删除任务
    """
    conn = get_db()
    try:
        cursor = conn.cursor()
        # 检查任务是否存在
        cursor.execute("SELECT id FROM work_tasks WHERE id = ?", (task_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="任务不存在")
        
        # 删除任务
        cursor.execute("DELETE FROM work_tasks WHERE id = ?", (task_id,))
        conn.commit()
        
        return {"message": "任务删除成功"}
    finally:
        conn.close()

@app.post("/api/tasks/summary/{week_end_date}")
def summarize_week_tasks(week_end_date: str):
    """
    汇总本周任务到周日
    """
    conn = get_db()
    try:
        cursor = conn.cursor()
        
        # 解析日期，计算本周一到周五的日期
        import datetime
        end_date = datetime.datetime.strptime(week_end_date, "%Y-%m-%d")
        
        # 确保输入的是周日
        if end_date.weekday() != 6:  # 0=周一, 6=周日
            raise HTTPException(status_code=400, detail="请输入周日的日期")
        
        # 计算本周一到周五的日期（只汇总周一到周五，排除周六）
        dates = []
        for i in range(5):  # 0-4 = 周一到周五
            date = end_date - datetime.timedelta(days=6-i)  # 周日-6天=周一
            dates.append(date.strftime("%Y-%m-%d"))
        
        # 查询本周一到周五的所有任务
        placeholders = ",".join(["?"] * len(dates))
        cursor.execute(
            f"SELECT * FROM work_tasks WHERE date IN ({placeholders}) ORDER BY date, part",
            dates
        )
        week_tasks = cursor.fetchall()
        
        # 按日期和时间段分组
        tasks_by_date = {}
        for task in week_tasks:
            task_dict = dict(task)
            date = task_dict['date']
            part = task_dict['part']
            
            if date not in tasks_by_date:
                tasks_by_date[date] = {'morning': '', 'afternoon': ''}
            
            if part == 'morning':
                tasks_by_date[date]['morning'] = task_dict.get('task_content', '')
            elif part == 'afternoon':
                tasks_by_date[date]['afternoon'] = task_dict.get('task_content', '')
        
        # 生成汇总内容
        summary_lines = []
        
        for date in dates:  # 按周一到周五的顺序
            if date not in tasks_by_date:
                continue
            
            date_tasks = tasks_by_date[date]
            morning_content = date_tasks.get('morning', '').strip()
            afternoon_content = date_tasks.get('afternoon', '').strip()
            
            # 如果当天无任务，跳过
            if not morning_content and not afternoon_content:
                continue
            
            # 添加日期
            summary_lines.append(f"{date}：")
            
            # 添加上午内容
            if morning_content:
                summary_lines.append(f"\n{morning_content}")
            
            # 添加下午内容
            if afternoon_content:
                summary_lines.append(f"\n{afternoon_content}")
            
            # 添加空行分隔
            summary_lines.append("")
        
        # 移除最后一个空行
        if summary_lines and summary_lines[-1] == "":
            summary_lines.pop()
        
        summary = "\n".join(summary_lines)
        
        # 检查周日是否已有任务记录
        cursor.execute(
            "SELECT id FROM work_tasks WHERE date = ? AND part = 'morning'",
            (week_end_date,)
        )
        existing_task = cursor.fetchone()
        
        if existing_task:
            # 更新现有任务
            cursor.execute(
                """
                UPDATE work_tasks 
                SET task_content = ?, task_type = 'completed', updated_at = CURRENT_TIMESTAMP 
                WHERE id = ?
                """,
                (summary, existing_task["id"])
            )
        else:
            # 创建新任务
            cursor.execute(
                """
                INSERT INTO work_tasks (date, part, task_content, task_type) 
                VALUES (?, ?, ?, ?)
                """,
                (week_end_date, 'morning', summary, 'completed')
            )
        
        conn.commit()
        
        return {"message": "本周任务汇总成功", "summary": summary}
    finally:
        conn.close()

# 周汇总API
@app.get("/api/week-summaries/{week_end_date}", response_model=Optional[WeekSummary])
def get_week_summary(week_end_date: str):
    """
    获取指定周的汇总
    """
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM week_summaries WHERE week_end_date = ?",
            (week_end_date,)
        )
        summary = cursor.fetchone()
        if summary:
            return dict(summary)
        return None
    finally:
        conn.close()

@app.post("/api/week-summaries", response_model=WeekSummary)
def create_or_update_week_summary(summary: WeekSummaryBase):
    """
    创建或更新周汇总
    """
    conn = get_db()
    try:
        cursor = conn.cursor()
        
        # 检查是否已存在
        cursor.execute(
            "SELECT id FROM week_summaries WHERE week_end_date = ?",
            (summary.week_end_date,)
        )
        existing = cursor.fetchone()
        
        if existing:
            # 更新
            cursor.execute(
                """
                UPDATE week_summaries 
                SET summary_content = ?, updated_at = CURRENT_TIMESTAMP 
                WHERE week_end_date = ?
                """,
                (summary.summary_content, summary.week_end_date)
            )
            summary_id = existing["id"]
        else:
            # 创建
            cursor.execute(
                """
                INSERT INTO week_summaries (week_end_date, summary_content) 
                VALUES (?, ?)
                """,
                (summary.week_end_date, summary.summary_content)
            )
            summary_id = cursor.lastrowid
        
        conn.commit()
        
        # 返回创建/更新的汇总
        cursor.execute("SELECT * FROM week_summaries WHERE id = ?", (summary_id,))
        result = cursor.fetchone()
        return dict(result)
    finally:
        conn.close()

@app.post("/api/week-summaries/regenerate/{week_end_date}", response_model=WeekSummary)
def regenerate_week_summary(week_end_date: str):
    """
    重新生成本周汇总
    """
    conn = get_db()
    try:
        cursor = conn.cursor()
        
        # 解析日期，计算本周一到周六的日期（包含周六）
        import datetime
        end_date = datetime.datetime.strptime(week_end_date, "%Y-%m-%d")
        
        # 确保输入的是周日
        if end_date.weekday() != 6:  # 0=周一, 6=周日
            raise HTTPException(status_code=400, detail="请输入周日的日期")
        
        # 计算本周一到周六的日期
        dates = []
        for i in range(6):  # 0-5 = 周一到周六
            date = end_date - datetime.timedelta(days=6-i)  # 周日-6天=周一
            dates.append(date.strftime("%Y-%m-%d"))
        
        # 查询本周一到周六的所有任务
        placeholders = ",".join(["?"] * len(dates))
        cursor.execute(
            f"SELECT * FROM work_tasks WHERE date IN ({placeholders}) ORDER BY date, part",
            dates
        )
        week_tasks = cursor.fetchall()
        
        # 按日期和时间段分组
        tasks_by_date = {}
        for task in week_tasks:
            task_dict = dict(task)
            date = task_dict['date']
            part = task_dict['part']
            
            if date not in tasks_by_date:
                tasks_by_date[date] = {'morning': '', 'afternoon': ''}
            
            if part == 'morning':
                tasks_by_date[date]['morning'] = task_dict.get('task_content', '')
            elif part == 'afternoon':
                tasks_by_date[date]['afternoon'] = task_dict.get('task_content', '')
        
        # 生成汇总内容
        summary_lines = []
        
        for date in dates:  # 按周一到周六的顺序
            if date not in tasks_by_date:
                continue
            
            date_tasks = tasks_by_date[date]
            morning_content = date_tasks.get('morning', '').strip()
            afternoon_content = date_tasks.get('afternoon', '').strip()
            
            # 如果当天无任务，跳过
            if not morning_content and not afternoon_content:
                continue
            
            # 添加日期
            summary_lines.append(f"{date}：")
            
            # 添加上午内容
            if morning_content:
                summary_lines.append(f"\n{morning_content}")
            
            # 添加下午内容
            if afternoon_content:
                summary_lines.append(f"\n{afternoon_content}")
            
            # 添加空行分隔
            summary_lines.append("")
        
        # 移除最后一个空行
        if summary_lines and summary_lines[-1] == "":
            summary_lines.pop()
        
        summary = "\n".join(summary_lines)
        
        # 检查是否已存在汇总
        cursor.execute(
            "SELECT id FROM week_summaries WHERE week_end_date = ?",
            (week_end_date,)
        )
        existing = cursor.fetchone()
        
        if existing:
            # 更新
            cursor.execute(
                """
                UPDATE week_summaries 
                SET summary_content = ?, updated_at = CURRENT_TIMESTAMP 
                WHERE week_end_date = ?
                """,
                (summary, week_end_date)
            )
            summary_id = existing["id"]
        else:
            # 创建
            cursor.execute(
                """
                INSERT INTO week_summaries (week_end_date, summary_content) 
                VALUES (?, ?)
                """,
                (week_end_date, summary)
            )
            summary_id = cursor.lastrowid
        
        conn.commit()
        
        # 返回创建/更新的汇总
        cursor.execute("SELECT * FROM week_summaries WHERE id = ?", (summary_id,))
        result = cursor.fetchone()
        return dict(result)
    finally:
        conn.close()

# 节假日与日期状态API
@app.get("/api/holidays", response_model=List[Holiday])
def get_holidays(year: Optional[int] = None):
    """
    按日期顺序获取全部或指定年份的节假日
    """
    conn = get_db()
    try:
        cursor = conn.cursor()
        if year is None:
            cursor.execute("SELECT * FROM holidays ORDER BY day, id")
        else:
            cursor.execute("SELECT * FROM holidays WHERE year = ? ORDER BY day, id", (year,))
        return [holiday_row_to_dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()


@app.post("/api/holidays", response_model=Holiday)
def create_holiday(holiday: HolidayBase):
    """
    新增节假日并自动维护该年度各节日的日期序号
    """
    data = normalize_holiday(holiday)
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM holidays WHERE day = ?", (data['day'],))
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail=f"{data['day']} 已存在节假日，请直接编辑")
        cursor.execute(
            """
            INSERT INTO holidays
                (year, day, holiday_code, holiday_code_text, holiday_seq, workday, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data['year'], data['day'], data['holiday_code'], data['holiday_code_text'],
                data['holiday_seq'], data['workday'], data['status']
            )
        )
        holiday_id = cursor.lastrowid
        resequence_holidays(cursor, {data['year']})
        conn.commit()
        cursor.execute("SELECT * FROM holidays WHERE id = ?", (holiday_id,))
        return holiday_row_to_dict(cursor.fetchone())
    finally:
        conn.close()


@app.post("/api/holidays/import")
def import_holidays(holidays: List[HolidayBase]):
    """
    批量导入节假日，同一天重复导入时更新已有记录
    """
    if not holidays:
        raise HTTPException(status_code=400, detail='导入内容不能为空')
    normalized = [normalize_holiday(holiday) for holiday in holidays]
    years = {item['year'] for item in normalized}
    conn = get_db()
    try:
        cursor = conn.cursor()
        for data in normalized:
            cursor.execute(
                """
                INSERT INTO holidays
                    (year, day, holiday_code, holiday_code_text, holiday_seq, workday, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(day) DO UPDATE SET
                    year = excluded.year,
                    holiday_code = excluded.holiday_code,
                    holiday_code_text = excluded.holiday_code_text,
                    holiday_seq = excluded.holiday_seq,
                    workday = excluded.workday,
                    status = excluded.status,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (
                    data['year'], data['day'], data['holiday_code'], data['holiday_code_text'],
                    data['holiday_seq'], data['workday'], data['status']
                )
            )
        resequence_holidays(cursor, years)
        conn.commit()
        return {'message': f'成功导入 {len(normalized)} 条节假日', 'count': len(normalized)}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@app.put("/api/holidays/{holiday_id}", response_model=Holiday)
def update_holiday(holiday_id: int, holiday: HolidayBase):
    """
    更新指定节假日并重新排序年度节日序号
    """
    data = normalize_holiday(holiday)
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM holidays WHERE id = ?", (holiday_id,))
        existing = cursor.fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail='节假日不存在')
        cursor.execute("SELECT id FROM holidays WHERE day = ? AND id != ?", (data['day'], holiday_id))
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail=f"{data['day']} 已存在其他节假日")
        cursor.execute(
            """
            UPDATE holidays SET
                year = ?, day = ?, holiday_code = ?, holiday_code_text = ?,
                holiday_seq = ?, workday = ?, status = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                data['year'], data['day'], data['holiday_code'], data['holiday_code_text'],
                data['holiday_seq'], data['workday'], data['status'], holiday_id
            )
        )
        resequence_holidays(cursor, {existing['year'], data['year']})
        conn.commit()
        cursor.execute("SELECT * FROM holidays WHERE id = ?", (holiday_id,))
        return holiday_row_to_dict(cursor.fetchone())
    finally:
        conn.close()


@app.delete("/api/holidays/{holiday_id}")
def delete_holiday(holiday_id: int):
    """
    删除节假日并补齐同年度同节日的后续序号
    """
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT year FROM holidays WHERE id = ?", (holiday_id,))
        existing = cursor.fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail='节假日不存在')
        cursor.execute("DELETE FROM holidays WHERE id = ?", (holiday_id,))
        resequence_holidays(cursor, {existing['year']})
        conn.commit()
        return {'message': '节假日删除成功'}
    finally:
        conn.close()


@app.get("/api/day-statuses", response_model=List[DayStatus])
def get_day_statuses():
    """
    获取全部人工选择的日期状态
    """
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT date, status FROM day_statuses ORDER BY date")
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()


@app.post("/api/day-statuses", response_model=DayStatus)
def save_day_status(day_status: DayStatus):
    """
    创建或更新指定日期的人工状态
    """
    validate_date_string(day_status.date, 'date')
    if day_status.status not in DAY_STATUS_VALUES:
        raise HTTPException(status_code=400, detail='不支持的日期状态')
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO day_statuses (date, status) VALUES (?, ?)
            ON CONFLICT(date) DO UPDATE SET status = excluded.status, updated_at = CURRENT_TIMESTAMP
            """,
            (day_status.date, day_status.status)
        )
        conn.commit()
        return day_status
    finally:
        conn.close()


@app.delete("/api/day-statuses/{date}")
def delete_day_status(date: str):
    """
    清除指定日期的人工状态，恢复日历默认规则
    """
    validate_date_string(date, 'date')
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM day_statuses WHERE date = ?", (date,))
        conn.commit()
        return {'message': '日期状态已恢复默认'}
    finally:
        conn.close()


# 访问密码 PIN 相关接口
@app.get("/api/auth/status")
def auth_status():
    """
    查询是否已设置访问密码 PIN
    """
    return {'hasPin': bool(get_setting('pin_hash'))}


@app.post("/api/auth/setup")
def auth_setup(payload: PinPayload):
    """
    首次设置访问密码 PIN，仅在尚未设置时允许
    """
    validate_pin(payload.pin)
    if get_setting('pin_hash'):
        raise HTTPException(status_code=400, detail='PIN 已设置，请直接验证')
    salt = os.urandom(16).hex()
    set_setting('pin_salt', salt)
    set_setting('pin_hash', hash_pin(payload.pin, salt))
    return {'message': 'PIN 设置成功'}


@app.post("/api/auth/verify")
def auth_verify(payload: PinPayload):
    """
    验证访问密码 PIN，返回是否匹配
    """
    pin_hash = get_setting('pin_hash', '')
    if not pin_hash:
        raise HTTPException(status_code=400, detail='尚未设置 PIN')
    salt = get_setting('pin_salt', '')
    return {'valid': hash_pin(payload.pin, salt) == pin_hash}


@app.post("/api/auth/change")
def auth_change(payload: PinChangePayload):
    """
    修改访问密码 PIN，需先验证旧 PIN
    """
    validate_pin(payload.new_pin)
    pin_hash = get_setting('pin_hash', '')
    if not pin_hash:
        raise HTTPException(status_code=400, detail='尚未设置 PIN')
    salt = get_setting('pin_salt', '')
    if hash_pin(payload.old_pin, salt) != pin_hash:
        raise HTTPException(status_code=400, detail='旧 PIN 验证失败')
    new_salt = os.urandom(16).hex()
    set_setting('pin_salt', new_salt)
    set_setting('pin_hash', hash_pin(payload.new_pin, new_salt))
    return {'message': 'PIN 修改成功'}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5035)
