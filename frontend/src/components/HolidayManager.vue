<template>
  <div class="modal-overlay" @click.self="emit('close')">
    <div class="modal-content holiday-manager">
      <div class="modal-header">
        <h3>节假日管理</h3>
        <div class="header-actions">
          <button class="tool-btn" @click="openImport">导入</button>
          <button class="tool-btn export" @click="exportCurrentYear">导出</button>
          <button class="close-btn" title="关闭" @click="emit('close')">×</button>
        </div>
      </div>

      <div class="manager-toolbar">
        <div class="year-switcher">
          <button class="year-btn" @click="changeYear(-1)">‹</button>
          <input
            v-model.number="selectedYear"
            class="year-input"
            type="number"
            min="1900"
            max="9999"
            aria-label="节假日年份"
            @change="normalizeYear"
          />
          <span>年</span>
          <button class="year-btn" @click="changeYear(1)">›</button>
        </div>
        <button class="primary-btn" :disabled="isAdding" @click="startAdd">新增节假日</button>
      </div>

      <div v-if="successMessage" class="message success">{{ successMessage }}</div>
      <div v-if="errorMessage" class="message error">{{ errorMessage }}</div>

      <div class="holiday-table-wrap">
        <table class="holiday-table">
          <thead>
            <tr>
              <th>日期</th>
              <th>节假日名称</th>
              <th>调休上班日期</th>
              <th>状态</th>
              <th class="action-column">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="holiday in sortedHolidays" :key="holiday.holidayId">
              <template v-if="editingId === holiday.holidayId && editForm">
                <td><input v-model="editForm.day" type="date" /></td>
                <td>
                  <select v-model="editForm.holidayCode">
                    <option v-for="item in holidayTypes" :key="item.code" :value="item.code">
                      {{ item.name }}
                    </option>
                  </select>
                </td>
                <td><input v-model="editForm.workday" type="date" /></td>
                <td>
                  <select v-model.number="editForm.status">
                    <option :value="1">启用</option>
                    <option :value="0">停用</option>
                  </select>
                </td>
                <td class="row-actions">
                  <button class="text-btn" :disabled="isSaving" @click="saveEdit">保存</button>
                  <button class="text-btn muted" @click="cancelEdit">取消</button>
                </td>
              </template>
              <template v-else>
                <td>{{ holiday.day }}</td>
                <td><span class="holiday-name">{{ holiday.holidayCodeText }}</span></td>
                <td>{{ holiday.workday || '—' }}</td>
                <td>
                  <span class="status-label" :class="{ disabled: holiday.status !== 1 }">
                    {{ holiday.status === 1 ? '启用' : '停用' }}
                  </span>
                </td>
                <td class="row-actions">
                  <button class="text-btn" @click="startEdit(holiday)">编辑</button>
                  <button class="text-btn danger" @click="removeHoliday(holiday)">删除</button>
                </td>
              </template>
            </tr>

            <tr v-if="isAdding && newHoliday" class="new-row">
              <td><input v-model="newHoliday.day" type="date" /></td>
              <td>
                <select v-model="newHoliday.holidayCode">
                  <option v-for="item in holidayTypes" :key="item.code" :value="item.code">
                    {{ item.name }}
                  </option>
                </select>
              </td>
              <td><input v-model="newHoliday.workday" type="date" /></td>
              <td>
                <select v-model.number="newHoliday.status">
                  <option :value="1">启用</option>
                  <option :value="0">停用</option>
                </select>
              </td>
              <td class="row-actions">
                <button class="text-btn" :disabled="isSaving" @click="saveNew">保存</button>
                <button class="text-btn muted" @click="cancelAdd">取消</button>
              </td>
            </tr>

            <tr v-if="!sortedHolidays.length && !isAdding">
              <td colspan="5" class="empty-cell">当前年份暂无节假日，可新增或通过右上角导入</td>
            </tr>
          </tbody>
        </table>
      </div>
      <div class="manager-footer">共 {{ sortedHolidays.length }} 条，按日期从早到晚展示</div>
    </div>
  </div>

  <div v-if="showImport" class="modal-overlay import-overlay" @click.self="closeImport">
    <div class="modal-content import-modal">
      <div class="modal-header">
        <h3>导入节假日</h3>
        <button class="close-btn" title="关闭" @click="closeImport">×</button>
      </div>
      <div class="import-body">
        <div class="import-tip">
          默认内容为格式样例，请替换为实际节假日数据后再导入。同一天重复导入时会更新已有记录。
        </div>
        <textarea v-model="importText" class="import-textarea" spellcheck="false"></textarea>
        <div class="field-help">
          <div><strong>holidayCode：</strong>YD 元旦、CJ 春节、QMJ 清明节、LDJ 劳动节、DWJ 端午节、ZQJ 中秋节、GQJ 国庆节</div>
          <div><strong>holidayCodeText：</strong>节日中文名称。编码与中文名称可只写一项，系统自动匹配补充。</div>
          <div><strong>holidaySeq：</strong>同一节日内按日期从早到晚编号，从 1 开始；保存后系统自动校正。</div>
          <div><strong>workday：</strong>调休上班日期，没有则填空字符串 ""。</div>
          <div><strong>status：</strong>1 表示启用，0 表示停用。</div>
          <div><strong>year / day：</strong>年份与日期，day 格式为 YYYY-MM-DD，且年份须与 year 一致。</div>
        </div>
        <div v-if="importError" class="message error">{{ importError }}</div>
      </div>
      <div class="modal-actions">
        <button class="secondary-btn" @click="closeImport">取消</button>
        <button class="primary-btn" :disabled="isImporting" @click="submitImport">
          {{ isImporting ? '导入中...' : '导入' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue';
import {
  createHoliday,
  deleteHoliday,
  importHolidays,
  updateHoliday,
  type Holiday,
  type HolidayInput,
} from '../api';

const props = defineProps<{
  holidays: Holiday[];
}>();

const emit = defineEmits<{
  close: [];
  changed: [];
}>();

const holidayTypes = [
  { code: 'YD', name: '元旦' },
  { code: 'CJ', name: '春节' },
  { code: 'QMJ', name: '清明节' },
  { code: 'LDJ', name: '劳动节' },
  { code: 'DWJ', name: '端午节' },
  { code: 'ZQJ', name: '中秋节' },
  { code: 'GQJ', name: '国庆节' },
];

const selectedYear = ref(new Date().getFullYear());
const editingId = ref<number | null>(null);
const editForm = ref<HolidayInput | null>(null);
const newHoliday = ref<HolidayInput | null>(null);
const isAdding = ref(false);
const isSaving = ref(false);
const showImport = ref(false);
const isImporting = ref(false);
const importText = ref('');
const importError = ref('');
const errorMessage = ref('');
const successMessage = ref('');

// 当前年份的列表始终按日期升序展示，新增行单独置于列表末尾
const sortedHolidays = computed(() => props.holidays
  .filter(item => item.year === selectedYear.value)
  .sort((a, b) => a.day.localeCompare(b.day) || a.holidayId - b.holidayId));

/** 切换管理年份并退出未完成的编辑状态 */
const changeYear = (delta: number) => {
  selectedYear.value = Math.min(9999, Math.max(1900, selectedYear.value + delta));
  cancelEdit();
  cancelAdd();
  errorMessage.value = '';
  successMessage.value = '';
};

/** 校验手动输入的年份范围 */
const normalizeYear = () => {
  if (!Number.isInteger(selectedYear.value)) {
    selectedYear.value = new Date().getFullYear();
  }
  selectedYear.value = Math.min(9999, Math.max(1900, selectedYear.value));
  cancelEdit();
  cancelAdd();
};

/** 在列表最后增加一条待保存的节假日编辑行 */
const startAdd = () => {
  cancelEdit();
  successMessage.value = '';
  errorMessage.value = '';
  newHoliday.value = {
    year: selectedYear.value,
    day: `${selectedYear.value}-01-01`,
    holidayCode: 'YD',
    workday: '',
    status: 1,
  };
  isAdding.value = true;
};

/** 取消新增并移除末尾编辑行 */
const cancelAdd = () => {
  isAdding.value = false;
  newHoliday.value = null;
};

/** 保存末尾的新增行，保存后列表重新按日期排序 */
const saveNew = async () => {
  if (!newHoliday.value) return;
  isSaving.value = true;
  errorMessage.value = '';
  try {
    await createHoliday({ ...newHoliday.value, year: selectedYear.value });
    cancelAdd();
    successMessage.value = '节假日新增成功';
    emit('changed');
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '新增节假日失败';
  } finally {
    isSaving.value = false;
  }
};

/** 进入行内编辑状态，节日名称通过枚举下拉框修改 */
const startEdit = (holiday: Holiday) => {
  cancelAdd();
  successMessage.value = '';
  errorMessage.value = '';
  editingId.value = holiday.holidayId;
  editForm.value = {
    year: holiday.year,
    day: holiday.day,
    holidayCode: holiday.holidayCode,
    holidayCodeText: holiday.holidayCodeText,
    holidaySeq: holiday.holidaySeq,
    workday: holiday.workday || '',
    status: holiday.status,
  };
};

/** 退出当前行内编辑状态 */
const cancelEdit = () => {
  editingId.value = null;
  editForm.value = null;
};

/** 保存当前行修改并刷新日历中的节假日标记 */
const saveEdit = async () => {
  if (!editingId.value || !editForm.value) return;
  isSaving.value = true;
  errorMessage.value = '';
  try {
    // 名称由后端根据编码自动补全，避免下拉框改码后名称仍为旧值导致的“编码与名称不匹配”
    await updateHoliday(editingId.value, {
      year: editForm.value.year,
      day: editForm.value.day,
      holidayCode: editForm.value.holidayCode,
      holidaySeq: editForm.value.holidaySeq,
      workday: editForm.value.workday || '',
      status: editForm.value.status,
    });
    cancelEdit();
    successMessage.value = '节假日保存成功';
    emit('changed');
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '保存节假日失败';
  } finally {
    isSaving.value = false;
  }
};

/** 删除指定节假日并刷新日历 */
const removeHoliday = async (holiday: Holiday) => {
  if (!window.confirm(`确定删除 ${holiday.day} ${holiday.holidayCodeText} 吗？`)) return;
  errorMessage.value = '';
  try {
    await deleteHoliday(holiday.holidayId);
    successMessage.value = '节假日删除成功';
    emit('changed');
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '删除节假日失败';
  }
};

/** 获取与当前管理年份一致的导入格式样例 */
const getImportTemplate = () => JSON.stringify([
  {
    year: selectedYear.value,
    day: `${selectedYear.value}-01-01`,
    holidayCode: 'YD',
    holidaySeq: 1,
    workday: '',
    status: 1,
  },
], null, 2);

/** 打开二次导入弹窗并填入格式样例 */
const openImport = () => {
  importText.value = getImportTemplate();
  importError.value = '';
  showImport.value = true;
};

/** 关闭导入弹窗并清理导入错误 */
const closeImport = () => {
  showImport.value = false;
  importError.value = '';
};

/** 解析输入的 JSON 数组并调用批量导入接口 */
const submitImport = async () => {
  importError.value = '';
  let data: HolidayInput[];
  try {
    const parsed = JSON.parse(importText.value);
    if (!Array.isArray(parsed) || parsed.length === 0) {
      throw new Error('请输入非空的 JSON 数组');
    }
    if (parsed.some(item => !item || typeof item !== 'object' || Array.isArray(item))) {
      throw new Error('数组中的每一项都必须是节假日对象');
    }
    data = parsed as HolidayInput[];
  } catch (error) {
    importError.value = error instanceof Error ? `JSON 格式错误：${error.message}` : 'JSON 格式错误';
    return;
  }

  isImporting.value = true;
  try {
    const result = await importHolidays(data);
    closeImport();
    successMessage.value = result.message;
    const importedYears = [...new Set(data.map(item => Number(item.year)))];
    if (importedYears.length === 1 && Number.isInteger(importedYears[0])) {
      selectedYear.value = importedYears[0];
    }
    emit('changed');
  } catch (error) {
    importError.value = error instanceof Error ? error.message : '导入节假日失败';
  } finally {
    isImporting.value = false;
  }
};

/** 将当前管理年份导出为与导入模板一致的 JSON 文件 */
const exportCurrentYear = () => {
  const data = sortedHolidays.value.map(item => ({
    year: item.year,
    day: item.day,
    holidayCode: item.holidayCode,
    holidaySeq: item.holidaySeq,
    workday: item.workday || '',
    status: item.status,
  }));
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `节假日_${selectedYear.value}.json`;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
};
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 1100;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  background: rgba(0, 0, 0, 0.7);
  backdrop-filter: blur(8px);
}

.modal-content {
  display: flex;
  flex-direction: column;
  width: min(1080px, 94vw);
  max-height: 88vh;
  overflow: hidden;
  color: var(--color-text-primary);
  background: var(--color-bg-modal);
  border: 1px solid var(--color-border-modal);
  border-radius: 18px;
  box-shadow: 0 24px 64px rgba(0, 0, 0, 0.45);
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-shrink: 0;
  padding: 16px 20px;
  border-bottom: 1px solid var(--color-border-cell);
}

.modal-header h3 {
  margin: 0;
  font-size: 18px;
}

.header-actions,
.year-switcher,
.row-actions,
.modal-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

button,
input,
select,
textarea {
  font: inherit;
}

button {
  cursor: pointer;
}

button:disabled {
  cursor: not-allowed;
  opacity: 0.55;
}

.tool-btn,
.primary-btn,
.secondary-btn,
.year-btn {
  padding: 8px 16px;
  color: var(--color-accent-cyan);
  background: rgba(var(--color-cyan-rgb), 0.1);
  border: 1px solid rgba(var(--color-cyan-rgb), 0.3);
  border-radius: 8px;
}

.tool-btn.export {
  color: var(--color-accent-green);
  background: rgba(var(--color-green-rgb), 0.1);
  border-color: rgba(var(--color-green-rgb), 0.3);
}

.primary-btn {
  color: #fff;
  background: linear-gradient(135deg, var(--color-accent-cyan), var(--color-accent-purple));
  border: none;
}

.secondary-btn {
  color: var(--color-text-secondary);
  background: transparent;
  border-color: var(--color-border-cell);
}

.close-btn {
  width: 32px;
  height: 32px;
  padding: 0;
  color: var(--color-text-secondary);
  font-size: 25px;
  line-height: 28px;
  background: transparent;
  border: none;
  border-radius: 7px;
}

.close-btn:hover {
  color: var(--color-text-primary);
  background: rgba(var(--color-cyan-rgb), 0.1);
}

.manager-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px 12px;
}

.year-switcher {
  color: var(--color-text-secondary);
}

.year-btn {
  width: 34px;
  height: 34px;
  padding: 0;
  font-size: 24px;
  line-height: 24px;
}

.year-input {
  width: 82px;
  padding: 6px 8px;
  text-align: center;
  color: var(--color-text-primary);
  background: var(--color-bg-task-section);
  border: 1px solid var(--color-border-cell);
  border-radius: 7px;
}

.holiday-table-wrap {
  flex: 1;
  min-height: 240px;
  margin: 0 20px;
  overflow: auto;
  border: 1px solid var(--color-border-cell);
  border-radius: 12px;
}

.holiday-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.holiday-table th,
.holiday-table td {
  padding: 12px 14px;
  text-align: left;
  border-bottom: 1px solid var(--color-border-cell);
}

.holiday-table th {
  position: sticky;
  top: 0;
  z-index: 1;
  color: var(--color-text-secondary);
  font-weight: 600;
  background: var(--color-bg-page);
}

.holiday-table tr:last-child td {
  border-bottom: none;
}

.holiday-table tbody tr:hover {
  background: rgba(var(--color-cyan-rgb), 0.035);
}

.holiday-table input,
.holiday-table select {
  width: 100%;
  min-width: 120px;
  padding: 7px 9px;
  color: var(--color-text-primary);
  background: var(--color-bg-task-section);
  border: 1px solid var(--color-border-cell);
  border-radius: 7px;
  color-scheme: dark;
}

/* 修复原生下拉列表在部分浏览器下白底白字导致选项空白 */
.holiday-table select option {
  color: #e5e7eb;
  background-color: #1b2142;
}

[data-theme="sunny"] .holiday-table input,
[data-theme="sunny"] .holiday-table select {
  color-scheme: light;
}

[data-theme="sunny"] .holiday-table select option {
  color: #1f2937;
  background-color: #ffffff;
}

.action-column {
  width: 130px;
}

.row-actions {
  white-space: nowrap;
}

.text-btn {
  padding: 3px 0;
  color: var(--color-accent-cyan);
  background: transparent;
  border: none;
}

.text-btn.danger {
  color: var(--color-accent-pink);
}

.text-btn.muted {
  color: var(--color-text-secondary);
}

.holiday-name {
  color: var(--color-accent-orange);
  font-weight: 600;
}

.status-label {
  color: var(--color-accent-green);
}

.status-label.disabled {
  color: var(--color-text-muted);
}

.new-row {
  background: rgba(var(--color-cyan-rgb), 0.06);
}

.empty-cell {
  height: 180px;
  text-align: center !important;
  color: var(--color-text-muted);
}

.manager-footer {
  padding: 12px 20px 16px;
  color: var(--color-text-muted);
  font-size: 12px;
}

.message {
  margin: 0 20px 12px;
  padding: 9px 12px;
  font-size: 13px;
  border-radius: 8px;
}

.message.success {
  color: var(--color-accent-green);
  background: rgba(var(--color-green-rgb), 0.1);
}

.message.error {
  color: var(--color-accent-pink);
  background: rgba(var(--color-pink-rgb), 0.1);
}

.import-overlay {
  z-index: 1200;
}

.import-modal {
  width: min(820px, 92vw);
}

.import-body {
  padding: 18px 20px;
  overflow-y: auto;
}

.import-tip {
  margin-bottom: 12px;
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.7;
}

.import-textarea {
  width: 100%;
  height: 230px;
  padding: 14px;
  resize: vertical;
  color: var(--color-text-primary);
  font-family: Consolas, 'Courier New', monospace;
  font-size: 13px;
  line-height: 1.6;
  background: rgba(0, 0, 0, 0.16);
  border: 1px solid var(--color-border-cell);
  border-radius: 10px;
  outline: none;
}

.import-textarea:focus {
  border-color: var(--color-accent-cyan);
}

.field-help {
  display: grid;
  gap: 6px;
  margin-top: 14px;
  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.65;
}

.field-help strong {
  color: var(--color-text-primary);
}

.import-body .message {
  margin: 12px 0 0;
}

.modal-actions {
  justify-content: flex-end;
  flex-shrink: 0;
  padding: 12px 20px;
  border-top: 1px solid var(--color-border-cell);
}
</style>
