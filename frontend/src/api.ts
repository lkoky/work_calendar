/**
 * API服务
 * 与后端API的交互功能
 */

import config from './config';

// API基础URL - 使用环境配置
const API_BASE_URL = config.apiBaseUrl;

// 任务类型定义
export interface Task {
  id: number;
  date: string;
  part: string;
  task_content: string;
  task_type: string;
  created_at: string;
  updated_at: string;
}

// 周汇总类型定义
export interface WeekSummary {
  id: number;
  week_end_date: string;
  summary_content: string;
  created_at: string;
  updated_at: string;
}

// 创建任务请求参数
export interface TaskCreate {
  date: string;
  part: string;
  task_content: string;
  task_type: string;
}

// 节假日保存参数，编码与中文名称可只填写其中一项
export interface HolidayInput {
  year: number;
  day: string;
  holidayCode?: string;
  holidayCodeText?: string;
  holidaySeq?: number;
  workday: string;
  status: number;
}

// 节假日完整数据
export interface Holiday extends HolidayInput {
  holidayId: number;
  holidayCode: string;
  holidayCodeText: string;
  holidaySeq: number;
}

export type DayStatusType = 'workday' | 'makeup' | 'leave' | 'rest' | 'holiday' | 'overtime';

// 单日状态数据
export interface DayStatus {
  date: string;
  status: DayStatusType;
}

/**
 * 从失败响应中提取后端返回的具体错误信息
 */
async function getResponseError(response: Response, fallback: string): Promise<Error> {
  try {
    const data = await response.json();
    if (typeof data.detail === 'string') return new Error(data.detail);
    if (Array.isArray(data.detail)) {
      return new Error(data.detail.map((item: any) => item.msg || JSON.stringify(item)).join('；'));
    }
    return new Error(fallback);
  } catch {
    return new Error(fallback);
  }
}

/**
 * 获取所有任务
 * @returns 任务列表
 */
export async function getTasks(): Promise<Task[]> {
  try {
    const response = await fetch(`${API_BASE_URL}/tasks`);
    if (!response.ok) {
      throw new Error('获取任务失败');
    }
    return await response.json();
  } catch (error) {
    console.error('获取任务失败:', error);
    return [];
  }
}

/**
 * 按日期获取任务
 * @param date 日期，格式：YYYY-MM-DD
 * @returns 任务列表
 */
export async function getTasksByDate(date: string): Promise<Task[]> {
  try {
    const response = await fetch(`${API_BASE_URL}/tasks/${date}`);
    if (!response.ok) {
      throw new Error('获取任务失败');
    }
    return await response.json();
  } catch (error) {
    console.error('获取任务失败:', error);
    return [];
  }
}

/**
 * 创建或更新任务
 * @param task 任务数据
 * @returns 创建或更新的任务
 */
export async function createTask(task: TaskCreate): Promise<Task> {
  try {
    const response = await fetch(`${API_BASE_URL}/tasks`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(task)
    });
    if (!response.ok) {
      throw new Error('创建任务失败');
    }
    return await response.json();
  } catch (error) {
    console.error('创建任务失败:', error);
    throw error;
  }
}

/**
 * 汇总本周任务到周日
 * @param weekEndDate 周日的日期，格式：YYYY-MM-DD
 * @returns 汇总结果
 */
export async function summarizeWeekTasks(weekEndDate: string): Promise<{ message: string; summary: string }> {
  try {
    const response = await fetch(`${API_BASE_URL}/tasks/summary/${weekEndDate}`, {
      method: 'POST'
    });
    if (!response.ok) {
      throw new Error('汇总任务失败');
    }
    return await response.json();
  } catch (error) {
    console.error('汇总任务失败:', error);
    throw error;
  }
}

/**
 * 获取周汇总
 * @param weekEndDate 周日的日期，格式：YYYY-MM-DD
 * @returns 周汇总数据
 */
export async function getWeekSummary(weekEndDate: string): Promise<WeekSummary | null> {
  try {
    const response = await fetch(`${API_BASE_URL}/week-summaries/${weekEndDate}`);
    if (!response.ok) {
      throw new Error('获取周汇总失败');
    }
    const data = await response.json();
    return data || null;
  } catch (error) {
    console.error('获取周汇总失败:', error);
    return null;
  }
}

/**
 * 重新生成本周汇总
 * @param weekEndDate 周日的日期，格式：YYYY-MM-DD
 * @returns 周汇总数据
 */
export async function regenerateWeekSummary(weekEndDate: string): Promise<WeekSummary> {
  try {
    const response = await fetch(`${API_BASE_URL}/week-summaries/regenerate/${weekEndDate}`, {
      method: 'POST'
    });
    if (!response.ok) {
      throw new Error('重新生成汇总失败');
    }
    return await response.json();
  } catch (error) {
    console.error('重新生成汇总失败:', error);
    throw error;
  }
}

/**
 * 保存周汇总
 * @param weekEndDate 周日的日期，格式：YYYY-MM-DD
 * @param summaryContent 汇总内容
 * @returns 周汇总数据
 */
export async function saveWeekSummary(weekEndDate: string, summaryContent: string): Promise<WeekSummary> {
  try {
    const response = await fetch(`${API_BASE_URL}/week-summaries`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        week_end_date: weekEndDate,
        summary_content: summaryContent
      })
    });
    if (!response.ok) {
      throw new Error('保存汇总失败');
    }
    return await response.json();
  } catch (error) {
    console.error('保存汇总失败:', error);
    throw error;
  }
}

/**
 * 获取节假日列表，可按年份筛选
 */
export async function getHolidays(year?: number): Promise<Holiday[]> {
  const query = year === undefined ? '' : `?year=${year}`;
  const response = await fetch(`${API_BASE_URL}/holidays${query}`);
  if (!response.ok) {
    throw await getResponseError(response, '获取节假日失败');
  }
  return await response.json();
}

/**
 * 新增一条节假日
 */
export async function createHoliday(holiday: HolidayInput): Promise<Holiday> {
  const response = await fetch(`${API_BASE_URL}/holidays`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(holiday),
  });
  if (!response.ok) {
    throw await getResponseError(response, '新增节假日失败');
  }
  return await response.json();
}

/**
 * 更新指定节假日
 */
export async function updateHoliday(holidayId: number, holiday: HolidayInput): Promise<Holiday> {
  const response = await fetch(`${API_BASE_URL}/holidays/${holidayId}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(holiday),
  });
  if (!response.ok) {
    throw await getResponseError(response, '更新节假日失败');
  }
  return await response.json();
}

/**
 * 删除指定节假日
 */
export async function deleteHoliday(holidayId: number): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/holidays/${holidayId}`, { method: 'DELETE' });
  if (!response.ok) {
    throw await getResponseError(response, '删除节假日失败');
  }
}

/**
 * 批量导入规范化前的节假日 JSON 数据
 */
export async function importHolidays(holidays: HolidayInput[]): Promise<{ message: string; count: number }> {
  const response = await fetch(`${API_BASE_URL}/holidays/import`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(holidays),
  });
  if (!response.ok) {
    throw await getResponseError(response, '导入节假日失败');
  }
  return await response.json();
}

/**
 * 获取所有人工设置的日期状态
 */
export async function getDayStatuses(): Promise<DayStatus[]> {
  const response = await fetch(`${API_BASE_URL}/day-statuses`);
  if (!response.ok) {
    throw await getResponseError(response, '获取日期状态失败');
  }
  return await response.json();
}

/**
 * 保存指定日期的人工状态
 */
export async function saveDayStatus(date: string, status: DayStatusType): Promise<DayStatus> {
  const response = await fetch(`${API_BASE_URL}/day-statuses`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ date, status }),
  });
  if (!response.ok) {
    throw await getResponseError(response, '保存日期状态失败');
  }
  return await response.json();
}

/**
 * 清除指定日期的人工状态
 */
export async function clearDayStatus(date: string): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/day-statuses/${date}`, { method: 'DELETE' });
  if (!response.ok) {
    throw await getResponseError(response, '恢复日期状态失败');
  }
}

/**
 * 查询是否已设置访问密码 PIN
 */
export async function getAuthStatus(): Promise<{ hasPin: boolean }> {
  const response = await fetch(`${API_BASE_URL}/auth/status`);
  if (!response.ok) {
    throw await getResponseError(response, '查询密码状态失败');
  }
  return await response.json();
}

/**
 * 首次设置访问密码 PIN
 */
export async function setupPin(pin: string): Promise<{ message: string }> {
  const response = await fetch(`${API_BASE_URL}/auth/setup`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ pin }),
  });
  if (!response.ok) {
    throw await getResponseError(response, '设置密码失败');
  }
  return await response.json();
}

/**
 * 验证访问密码 PIN
 */
export async function verifyPin(pin: string): Promise<{ valid: boolean }> {
  const response = await fetch(`${API_BASE_URL}/auth/verify`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ pin }),
  });
  if (!response.ok) {
    throw await getResponseError(response, '验证密码失败');
  }
  return await response.json();
}

/**
 * 修改访问密码 PIN
 */
export async function changePin(oldPin: string, newPin: string): Promise<{ message: string }> {
  const response = await fetch(`${API_BASE_URL}/auth/change`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ old_pin: oldPin, new_pin: newPin }),
  });
  if (!response.ok) {
    throw await getResponseError(response, '修改密码失败');
  }
  return await response.json();
}
