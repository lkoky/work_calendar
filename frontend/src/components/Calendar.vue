<template>
  <div class="calendar-container">
    <!-- 年月切换栏 -->
    <div class="calendar-header">
      <div class="month-navigation">
        <button @click="changeMonth(-1)" class="nav-btn" title="上一月">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="15 18 9 12 15 6"></polyline>
          </svg>
        </button>
        <h2 class="header-title">
          <span class="year">{{ currentYear }}</span>
          <span class="divider">·</span>
          <span class="month">{{ currentMonth }}月</span>
        </h2>
        <button @click="changeMonth(1)" class="nav-btn" title="下一月">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="9 18 15 12 9 6"></polyline>
          </svg>
        </button>
      </div>

      <div class="header-actions">
        <button @click="openStatistics" class="statistics-btn">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="4" y1="20" x2="4" y2="10"></line>
            <line x1="10" y1="20" x2="10" y2="4"></line>
            <line x1="16" y1="20" x2="16" y2="14"></line>
            <line x1="22" y1="20" x2="2" y2="20"></line>
          </svg>
          统计报表
        </button>
        <button @click="lockSystem" class="lock-btn" title="锁定系统">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect>
            <path d="M7 11V7a5 5 0 0 1 10 0v4"></path>
          </svg>
        </button>
        <button @click="openSettings" class="settings-btn" :title="'设置 · 当前主题：' + themeLabel">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="3"></circle>
            <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"></path>
          </svg>
        </button>
      </div>
    </div>
    
    <!-- 周数和年份百分比 -->
    <div class="week-info">
      <div v-for="(week, index) in calendarWeeks" :key="index" class="week-row">
        <div class="week-number">
          <div class="week-label">第{{ getWeekNumber(week[0]) }}周</div>
          <div class="progress-bar">
            <div class="progress-fill" :style="{ width: getYearPercentage(week[0]) + '%' }"></div>
          </div>
          <span class="year-percentage">{{ getYearPercentage(week[0]) }}%</span>
        </div>
        
        <!-- 日历格子 -->
        <div class="week-days">
          <div 
            v-for="day in week" 
            :key="day.date" 
            class="day-cell"
            :class="[
              {
                'other-month': !day.isCurrentMonth,
                'today': day.isToday,
                'selected-day': selectedDate === day.date,
                'weekend': day.weekday === 0 || day.weekday === 6
              },
              `status-${getDayStateInfo(day.date).currentStatus}`
            ]"
            @click="handleDayClick(day)"
          >
            <div class="day-number">
              <span class="date-num">{{ day.day }}</span>
              <!-- 状态切换按钮：与日期、周几同行，居中显示 -->
              <div class="day-status-buttons" @click.stop>
                <button
                  v-for="option in getDayStateInfo(day.date).options"
                  :key="option.value"
                  class="day-status-btn"
                  :class="[`opt-${option.value}`, { active: getDayStateInfo(day.date).currentStatus === option.value }]"
                  :disabled="statusSavingDate === day.date"
                  :title="option.label"
                  @click.stop="changeDayStatus(day.date, option.value)"
                >
                  {{ option.label }}
                </button>
              </div>
              <span class="weekday-label">{{ getWeekdayLabel(day.weekday) }}</span>
            </div>
            
            <!-- 统一任务区域（合并展示 morning + afternoon 历史数据） -->
            <div class="tasks-wrapper">
              <div 
                class="task-section" 
                :class="(day.weekday === 0 || day.weekday === 6) ? 'weekend-task' : 'unified'"
              >
                <div v-if="getMergedTaskContent(day.date)" class="task-content">
                  {{ getMergedTaskContent(day.date) }}
                </div>
                <div v-else class="task-placeholder">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <circle cx="12" cy="12" r="10"></circle>
                    <line x1="12" y1="8" x2="12" y2="12"></line>
                    <line x1="12" y1="16" x2="12.01" y2="16"></line>
                  </svg>
                  {{ day.weekday === 0 ? '添加重点' : '添加任务' }}
                </div>
              </div>
              <!-- 周日汇总按钮 -->
              <div v-if="day.weekday === 0" class="summary-btn" @click.stop="handleSummaryClick(day.date)">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                  <polyline points="14 2 14 8 20 8"></polyline>
                  <line x1="16" y1="13" x2="8" y2="13"></line>
                  <line x1="16" y1="17" x2="8" y2="17"></line>
                  <polyline points="10 9 9 9 8 9"></polyline>
                </svg>
                汇总本周
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 任务编辑弹窗 -->
    <div v-if="showEditModal" class="modal-overlay" @click.self="closeModal">
      <div class="modal-content">
        <div class="modal-header">
          <h3>{{ editDate }} 当日任务</h3>
          <button @click="closeModal" class="close-btn">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"></line>
              <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
          </button>
        </div>
        
        <div class="modal-body" style="padding:0">
          <div class="modal-task-section">
            <MdEditor
              v-model="editContent"
              placeholder="请输入任务内容（支持 Markdown 格式）..."
              language="zh-CN"
              :toolbars="editorToolbars"
              :screenfull="true"
              :preview="false"
              :style="{ height: '500px' }"
              class="md-editor"
            />
          </div>
        </div>
        
        <div class="modal-actions">
          <button @click="closeModal" class="btn cancel">取消</button>
          <button @click="copyTaskContent" class="btn copy">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
              <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
            </svg>
            复制
          </button>
          <button @click="saveTask" class="btn save">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"></path>
              <polyline points="17 21 17 13 7 13 7 21"></polyline>
              <polyline points="7 3 7 8 15 8"></polyline>
            </svg>
            保存
          </button>
        </div>
      </div>
    </div>
  </div>

  <!-- 周汇总弹窗 -->
  <div v-if="showSummaryModal" class="modal-overlay" @click.self="closeSummaryModal">
    <div class="modal-content">
      <div class="modal-header">
        <div style="display: flex; align-items: center; gap: 12px;">
          <button 
            @click="handleRegenerateSummary" 
            class="btn"
            :disabled="isRegenerating"
            style="background: linear-gradient(135deg, var(--color-accent-orange) 0%, #d97706 100%); padding: 8px 16px; font-size: 12px; border-radius: 8px;"
          >
            <svg v-if="isRegenerating" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10" stroke-dasharray="30" stroke-dashoffset="10">
                <animateTransform attributeName="transform" type="rotate" from="0 12 12" to="360 12 12" dur="1s" repeatCount="indefinite"/>
              </circle>
            </svg>
            <svg v-else width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="23 4 23 10 17 10"></polyline>
              <polyline points="1 20 1 14 7 14"></polyline>
              <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"></path>
            </svg>
            {{ isRegenerating ? '重新汇总中...' : '重新汇总' }}
          </button>
          <h3>{{ summaryDate }} 周汇总</h3>
        </div>
        <button @click="closeSummaryModal" class="close-btn">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="18" y1="6" x2="6" y2="18"></line>
            <line x1="6" y1="6" x2="18" y2="18"></line>
          </svg>
        </button>
      </div>
      
      <div class="modal-body" style="padding:0">
        <div class="modal-task-section" style="padding:0">
          <MdEditor
            v-model="summaryContent"
            placeholder="点击'重新汇总'按钮生成周汇总..."
            language="zh-CN"
            :toolbars="editorToolbars"
            :preview="false"
            :style="{ height: '500px' }"
            class="md-editor"
          />
        </div>
      </div>
      
      <div class="modal-actions">
        <button @click="closeSummaryModal" class="btn cancel">关闭</button>
        <button @click="copySummaryContent" class="btn copy">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
            <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
          </svg>
          复制
        </button>
        <button 
          @click="handleSaveSummary" 
          class="btn"
          :disabled="isSaving"
          style="background: linear-gradient(135deg, #10b981 0%, #059669 100%);"
        >
          <svg v-if="isSaving" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10" stroke-dasharray="30" stroke-dashoffset="10">
              <animateTransform attributeName="transform" type="rotate" from="0 12 12" to="360 12 12" dur="1s" repeatCount="indefinite"/>
            </circle>
          </svg>
          <svg v-else width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"></path>
            <polyline points="17 21 17 13 7 13 7 21"></polyline>
            <polyline points="7 3 7 8 15 8"></polyline>
          </svg>
          {{ isSaving ? '保存中...' : '保存' }}
        </button>
      </div>
    </div>
  </div>

  <!-- 设置弹窗：外观风格与数据管理 -->
  <div v-if="showSettingsModal" class="modal-overlay" @click.self="showSettingsModal = false">
    <div class="modal-content settings-modal">
      <div class="modal-header">
        <h3>设置</h3>
        <button @click="showSettingsModal = false" class="close-btn">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="18" y1="6" x2="6" y2="18"></line>
            <line x1="6" y1="6" x2="18" y2="18"></line>
          </svg>
        </button>
      </div>
      <div class="settings-body">
        <section class="settings-section">
          <h4>外观风格</h4>
          <div class="settings-theme-grid">
            <button
              @click="applyTheme('night')"
              class="theme-option"
              :class="{ active: currentTheme === 'night' }"
            >
              <span class="theme-dot night"></span>
              <span class="theme-name">星夜</span>
              <span class="theme-desc">深邃静谧</span>
            </button>
            <button
              @click="applyTheme('sunny')"
              class="theme-option"
              :class="{ active: currentTheme === 'sunny' }"
            >
              <span class="theme-dot sunny"></span>
              <span class="theme-name">暖阳</span>
              <span class="theme-desc">明亮清新</span>
            </button>
          </div>
        </section>
        <section class="settings-section">
          <h4>基础设置</h4>
          <div class="data-management-grid">
            <button class="data-management-btn" @click="openChangePin">
              <span class="management-title">修改密码</span>
              <span class="management-desc">修改访问系统的 PIN 密码</span>
            </button>
          </div>
        </section>
        <section class="settings-section">
          <h4>数据管理</h4>
          <div class="data-management-grid">
            <button class="data-management-btn holiday" @click="openHolidayManager">
              <span class="management-title">节假日管理</span>
              <span class="management-desc">维护法定节假日与调休补班日期</span>
            </button>
            <button class="data-management-btn" @click="exportCurrentMonth">
              <span class="management-title">导出当月</span>
              <span class="management-desc">导出 {{ currentYear }} 年 {{ currentMonth }} 月日历</span>
            </button>
            <button class="data-management-btn year" @click="exportCurrentYear">
              <span class="management-title">导出当年</span>
              <span class="management-desc">导出 {{ currentYear }} 年全年日历</span>
            </button>
          </div>
        </section>
      </div>
    </div>
  </div>

  <!-- 全年按月统计报表 -->
  <div v-if="showStatisticsModal" class="modal-overlay" @click.self="showStatisticsModal = false">
    <div class="modal-content statistics-modal">
      <div class="modal-header">
        <div class="statistics-year-nav">
          <button @click="changeStatisticsYear(-1)" class="year-nav-btn" title="上一年">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="15 18 9 12 15 6"></polyline>
            </svg>
          </button>
          <h3>{{ statisticsYear }} 年统计报表</h3>
          <button @click="changeStatisticsYear(1)" class="year-nav-btn" title="下一年">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="9 18 15 12 9 6"></polyline>
            </svg>
          </button>
        </div>
        <button @click="showStatisticsModal = false" class="close-btn">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="18" y1="6" x2="6" y2="18"></line>
            <line x1="6" y1="6" x2="18" y2="18"></line>
          </svg>
        </button>
      </div>
      <div class="statistics-body">
        <div class="statistics-tip">按当前日期状态统计；工作日包含补班，休息日包含法定节假日。</div>
        <table class="statistics-table">
          <thead>
            <tr>
              <th>月份</th>
              <th>工作日</th>
              <th>请假日</th>
              <th>休息日</th>
              <th>加班日</th>
              <th>合计</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in yearlyStatistics" :key="item.month">
              <td>{{ item.month }} 月</td>
              <td>{{ item.workday }}</td>
              <td>{{ item.leave }}</td>
              <td>{{ item.rest }}</td>
              <td>{{ item.overtime }}</td>
              <td>{{ item.total }}</td>
            </tr>
          </tbody>
          <tfoot>
            <tr>
              <td>全年合计</td>
              <td>{{ yearlyTotals.workday }}</td>
              <td>{{ yearlyTotals.leave }}</td>
              <td>{{ yearlyTotals.rest }}</td>
              <td>{{ yearlyTotals.overtime }}</td>
              <td>{{ yearlyTotals.total }}</td>
            </tr>
          </tfoot>
        </table>
      </div>
    </div>
  </div>

  <HolidayManager
    v-if="showHolidayManager"
    :holidays="holidays"
    @changed="fetchHolidays"
    @close="showHolidayManager = false"
  />

  <!-- 首次设置访问密码 PIN -->
  <div v-if="showSetupPinModal" class="modal-overlay">
    <div class="modal-content pin-modal">
      <div class="modal-header">
        <h3>设置访问密码</h3>
      </div>
      <div class="pin-body">
        <p class="pin-tip">首次使用，请设置 4~6 位数字 PIN 密码用于保护数据。</p>
        <div class="pin-field">
          <label>输入 PIN</label>
          <input
            v-model="setupPinValue"
            type="password"
            inputmode="numeric"
            maxlength="6"
            placeholder="4~6 位数字"
          />
        </div>
        <div class="pin-field">
          <label>确认 PIN</label>
          <input
            v-model="setupPinConfirm"
            type="password"
            inputmode="numeric"
            maxlength="6"
            placeholder="再次输入 PIN"
            @keyup.enter="submitSetupPin"
          />
        </div>
        <button class="pin-primary-btn" @click="submitSetupPin">确认设置</button>
      </div>
    </div>
  </div>

  <!-- 锁定蒙层，需输入 PIN 解锁 -->
  <div v-if="showUnlockModal" class="modal-overlay lock-overlay">
    <div class="modal-content pin-modal">
      <div class="modal-header">
        <h3>系统已锁定</h3>
      </div>
      <div class="pin-body">
        <p class="pin-tip">请输入 PIN 密码解锁后才能继续使用。</p>
        <div class="pin-field">
          <label>PIN 密码</label>
          <input
            v-model="unlockPinValue"
            type="password"
            inputmode="numeric"
            maxlength="6"
            placeholder="请输入 PIN"
            autofocus
            @keyup.enter="submitUnlock"
          />
        </div>
        <button class="pin-primary-btn" @click="submitUnlock">解锁</button>
      </div>
    </div>
  </div>

  <!-- 修改访问密码 PIN -->
  <div v-if="showChangePinModal" class="modal-overlay" @click.self="showChangePinModal = false">
    <div class="modal-content pin-modal">
      <div class="modal-header">
        <h3>修改密码</h3>
        <button @click="showChangePinModal = false" class="close-btn">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="18" y1="6" x2="6" y2="18"></line>
            <line x1="6" y1="6" x2="18" y2="18"></line>
          </svg>
        </button>
      </div>
      <div class="pin-body">
        <div class="pin-field">
          <label>旧 PIN</label>
          <input v-model="oldPinValue" type="password" inputmode="numeric" maxlength="6" placeholder="请输入旧 PIN" />
        </div>
        <div class="pin-field">
          <label>新 PIN</label>
          <input v-model="newPinValue" type="password" inputmode="numeric" maxlength="6" placeholder="4~6 位数字" />
        </div>
        <div class="pin-field">
          <label>确认新 PIN</label>
          <input
            v-model="newPinConfirm"
            type="password"
            inputmode="numeric"
            maxlength="6"
            placeholder="再次输入新 PIN"
            @keyup.enter="submitChangePin"
          />
        </div>
        <button class="pin-primary-btn" @click="submitChangePin">确认修改</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount } from 'vue';
import {
  getTasks,
  createTask,
  getWeekSummary,
  regenerateWeekSummary,
  saveWeekSummary,
  getHolidays,
  getDayStatuses,
  saveDayStatus,
  getAuthStatus,
  setupPin,
  verifyPin,
  changePin,
  type Holiday,
  type DayStatusType,
} from '../api';
import HolidayManager from './HolidayManager.vue';
import { MdEditor, config, zh_CN } from 'md-editor-v3';
import 'md-editor-v3/lib/style.css';

// 覆盖编辑器原生「预览」按钮文案为「分屏预览」，其余沿用中文语言包
config({
  editorConfig: {
    languageUserDefined: {
      'zh-CN': {
        ...zh_CN,
        toolbarTips: { ...zh_CN.toolbarTips, preview: '分屏预览' },
      },
    },
  },
});
import * as XLSX from 'xlsx';
import MarkdownIt from 'markdown-it';

// Markdown 渲染器（用于把 Markdown 源码渲染为 HTML，便于复制渲染后的内容）
const md = new MarkdownIt({
  html: false,
  breaks: true,
  linkify: true,
});

/** 将 Date 转换为本地时区的 YYYY-MM-DD 字符串 */
const formatDateString = (date: Date): string => {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
};

/** 获取本地时区的今天日期 */
const getTodayStr = () => formatDateString(new Date());

// 响应式数据
const currentDate = ref(new Date());
const todayStr = ref(getTodayStr());
const selectedDate = ref(todayStr.value);
let todayCheckTimer: number | undefined;
const tasks = ref<any[]>([]);
const holidays = ref<Holiday[]>([]);
const dayStatuses = ref<Record<string, DayStatusType>>({});
const statusSavingDate = ref('');
const showEditModal = ref(false);
const editDate = ref('');
const editContent = ref('');
const showSettingsModal = ref(false);
const showHolidayManager = ref(false);
const showStatisticsModal = ref(false);
const statisticsYear = ref(new Date().getFullYear());

// ===== 访问密码 PIN 相关状态 =====
const showSetupPinModal = ref(false);
const showUnlockModal = ref(false);
const showChangePinModal = ref(false);
const setupPinValue = ref('');
const setupPinConfirm = ref('');
const unlockPinValue = ref('');
const oldPinValue = ref('');
const newPinValue = ref('');
const newPinConfirm = ref('');

// 周汇总弹窗
const showSummaryModal = ref(false);
const summaryDate = ref('');
const summaryContent = ref('');
const isRegenerating = ref(false);
const isSaving = ref(false);

// ===== 主题系统 =====
const currentTheme = ref<'night' | 'sunny'>('night');
const THEME_LABEL: Record<string, string> = { night: '星夜', sunny: '暖阳' };
const themeLabel = computed(() => THEME_LABEL[currentTheme.value]);

/** 打开设置弹窗 */
const openSettings = () => {
  showSettingsModal.value = true;
};

/** 打开统计报表：默认展示当前年份 */
const openStatistics = () => {
  statisticsYear.value = currentYear.value;
  showStatisticsModal.value = true;
};

/** 切换统计报表年份 */
const changeStatisticsYear = (delta: number) => {
  statisticsYear.value += delta;
};

/** 应用指定主题：设置 data-theme + 持久化到 localStorage */
const applyTheme = (theme: 'night' | 'sunny') => {
  currentTheme.value = theme;
  document.documentElement.setAttribute('data-theme', theme);
  localStorage.setItem('work_calendar_theme', theme);
};

/** 初始化主题：从 localStorage 读取，或默认星夜 */
const initTheme = () => {
  const saved = localStorage.getItem('work_calendar_theme') as 'night' | 'sunny' | null;
  const theme = saved || 'night';
  currentTheme.value = theme;
  document.documentElement.setAttribute('data-theme', theme);
};

/** 从数据管理中打开节假日管理弹窗 */
const openHolidayManager = () => {
  showSettingsModal.value = false;
  showHolidayManager.value = true;
};

// ===== 访问密码 PIN 逻辑 =====
const PIN_UNLOCK_KEY = 'work_calendar_unlocked_date';

/** 判断今天是否已通过 PIN 验证 */
const isUnlockedToday = (): boolean => {
  return localStorage.getItem(PIN_UNLOCK_KEY) === getTodayStr();
};

/** 标记今天已通过 PIN 验证 */
const markUnlockedToday = () => {
  localStorage.setItem(PIN_UNLOCK_KEY, getTodayStr());
};

/** 锁定系统：显示锁定蒙层 */
const lockSystem = () => {
  showUnlockModal.value = true;
  unlockPinValue.value = '';
};

/** 校验 PIN 是否为 4~6 位数字 */
const isValidPin = (pin: string): boolean => /^\d{4,6}$/.test(pin);

/** 初始化访问密码：首次设置 PIN，或每日首次验证 */
const initAuth = async () => {
  try {
    const { hasPin } = await getAuthStatus();
    if (!hasPin) {
      showSetupPinModal.value = true;
    } else if (!isUnlockedToday()) {
      showUnlockModal.value = true;
    }
  } catch (error) {
    console.error('获取密码状态失败:', error);
  }
};

/** 提交首次设置的 PIN */
const submitSetupPin = async () => {
  const pin = setupPinValue.value.trim();
  if (!isValidPin(pin)) {
    alert('PIN 必须是 4~6 位数字');
    return;
  }
  if (pin !== setupPinConfirm.value.trim()) {
    alert('两次输入的 PIN 不一致');
    return;
  }
  try {
    await setupPin(pin);
    markUnlockedToday();
    showSetupPinModal.value = false;
    setupPinValue.value = '';
    setupPinConfirm.value = '';
  } catch (error) {
    alert(error instanceof Error ? error.message : '设置密码失败');
  }
};

/** 提交解锁 PIN 验证 */
const submitUnlock = async () => {
  const pin = unlockPinValue.value.trim();
  if (!isValidPin(pin)) {
    alert('PIN 必须是 4~6 位数字');
    return;
  }
  try {
    const { valid } = await verifyPin(pin);
    if (valid) {
      markUnlockedToday();
      showUnlockModal.value = false;
      unlockPinValue.value = '';
    } else {
      alert('PIN 错误，请重试');
      unlockPinValue.value = '';
    }
  } catch (error) {
    alert(error instanceof Error ? error.message : '验证失败');
  }
};

/** 从设置中打开修改密码弹窗 */
const openChangePin = () => {
  showSettingsModal.value = false;
  showChangePinModal.value = true;
  oldPinValue.value = '';
  newPinValue.value = '';
  newPinConfirm.value = '';
};

/** 提交修改密码 */
const submitChangePin = async () => {
  const oldPin = oldPinValue.value.trim();
  const newPin = newPinValue.value.trim();
  if (!isValidPin(newPin)) {
    alert('新 PIN 必须是 4~6 位数字');
    return;
  }
  if (newPin !== newPinConfirm.value.trim()) {
    alert('两次输入的新 PIN 不一致');
    return;
  }
  try {
    await changePin(oldPin, newPin);
    markUnlockedToday();
    showChangePinModal.value = false;
    oldPinValue.value = '';
    newPinValue.value = '';
    newPinConfirm.value = '';
    alert('密码修改成功');
  } catch (error) {
    alert(error instanceof Error ? error.message : '修改密码失败');
  }
};

// Markdown 编辑器工具栏配置
const editorToolbars = [
  'bold',
  'underline',
  'italic',
  '-',
  'title',
  'strikeThrough',
  'sub',
  'sup',
  'quote',
  'unorderedList',
  'orderedList',
  '-',
  'codeRow',
  'code',
  'link',
  'image',
  'table',
  '-',
  'revoke',
  'next',
  '=',
  'pageFullscreen',
  'fullscreen',
  'syncScroll',
  // 编辑器原生的「编辑 / 分屏预览」切换，默认仅编辑（preview=false）
  'preview'
];

// 计算当前年月
const currentYear = computed(() => currentDate.value.getFullYear());
const currentMonth = computed(() => currentDate.value.getMonth() + 1);

interface DayStateOption {
  value: DayStatusType;
  label: string;
}

interface DayStateInfo {
  baseStatus: DayStatusType;
  currentStatus: DayStatusType;
  currentLabel: string;
  options: DayStateOption[];
}

// 仅启用状态的节假日参与日历展示和默认状态计算
const holidayMap = computed(() => {
  const result = new Map<string, Holiday>();
  holidays.value.filter(item => item.status === 1).forEach(item => result.set(item.day, item));
  return result;
});

// 从每个节日的 workday 字段反向建立补班日期索引
const makeupDayMap = computed(() => {
  const result = new Map<string, Holiday>();
  holidays.value
    .filter(item => item.status === 1 && item.workday)
    .forEach(item => {
      if (!result.has(item.workday)) result.set(item.workday, item);
    });
  return result;
});

/** 获取指定日期对应的启用节假日 */
const getHolidayByDate = (date: string): Holiday | undefined => holidayMap.value.get(date);

/** 获取指定日期对应的补班配置 */
const getMakeupByDate = (date: string): Holiday | undefined => makeupDayMap.value.get(date);

/** 根据节假日、补班与星期规则计算当天状态及两个可用切换项 */
const getDayStateInfo = (date: string): DayStateInfo => {
  const holiday = getHolidayByDate(date);
  const makeup = getMakeupByDate(date);
  const weekday = new Date(`${date}T00:00:00`).getDay();
  let baseStatus: DayStatusType;
  let options: DayStateOption[];

  if (holiday) {
    baseStatus = 'holiday';
    options = [
      { value: 'holiday', label: holiday.holidayCodeText },
      { value: 'overtime', label: '加班' },
    ];
  } else if (makeup) {
    baseStatus = 'makeup';
    options = [
      { value: 'makeup', label: '补班' },
      { value: 'leave', label: '请假' },
    ];
  } else if (weekday === 0 || weekday === 6) {
    baseStatus = 'rest';
    options = [
      { value: 'rest', label: '休息日' },
      { value: 'overtime', label: '加班' },
    ];
  } else {
    baseStatus = 'workday';
    options = [
      { value: 'workday', label: '工作日' },
      { value: 'leave', label: '请假' },
    ];
  }

  const savedStatus = dayStatuses.value[date];
  const currentStatus = options.some(option => option.value === savedStatus) ? savedStatus : baseStatus;
  const currentOption = options.find(option => option.value === currentStatus) || options[0];
  return {
    baseStatus,
    currentStatus,
    currentLabel: currentOption.label,
    options,
  };
};

/** 保存指定日期的状态，并同步刷新日历标记与统计 */
const changeDayStatus = async (date: string, status: DayStatusType) => {
  if (statusSavingDate.value === date || getDayStateInfo(date).currentStatus === status) return;
  statusSavingDate.value = date;
  try {
    await saveDayStatus(date, status);
    dayStatuses.value = { ...dayStatuses.value, [date]: status };
    selectedDate.value = date;
  } catch (error) {
    console.error('保存日期状态失败:', error);
    alert(error instanceof Error ? error.message : '保存日期状态失败');
  } finally {
    statusSavingDate.value = '';
  }
};

/** 获取全部节假日，供日历与管理弹窗共用 */
const fetchHolidays = async () => {
  try {
    holidays.value = await getHolidays();
  } catch (error) {
    console.error('获取节假日失败:', error);
  }
};

/** 获取全部日期状态并转换为日期索引 */
const fetchDayStatuses = async () => {
  try {
    const result = await getDayStatuses();
    dayStatuses.value = Object.fromEntries(result.map(item => [item.date, item.status]));
  } catch (error) {
    console.error('获取日期状态失败:', error);
  }
};

// 按自然月汇总四种统计维度，补班计入工作日，法定节假日计入休息日
const yearlyStatistics = computed(() => {
  const result = [] as Array<{
    month: number;
    workday: number;
    leave: number;
    rest: number;
    overtime: number;
    total: number;
  }>;
  const year = statisticsYear.value;
  for (let month = 1; month <= 12; month++) {
    const daysInMonth = new Date(year, month, 0).getDate();
    const item = { month, workday: 0, leave: 0, rest: 0, overtime: 0, total: daysInMonth };
    for (let day = 1; day <= daysInMonth; day++) {
      const date = formatDateString(new Date(year, month - 1, day));
      const status = getDayStateInfo(date).currentStatus;
      if (status === 'workday' || status === 'makeup') item.workday++;
      else if (status === 'leave') item.leave++;
      else if (status === 'overtime') item.overtime++;
      else item.rest++;
    }
    result.push(item);
  }
  return result;
});

// 全年合计随各月状态统计自动更新
const yearlyTotals = computed(() => yearlyStatistics.value.reduce((total, item) => ({
  workday: total.workday + item.workday,
  leave: total.leave + item.leave,
  rest: total.rest + item.rest,
  overtime: total.overtime + item.overtime,
  total: total.total + item.total,
}), { workday: 0, leave: 0, rest: 0, overtime: 0, total: 0 }));

// 生成日历数据
const calendarWeeks = computed(() => {
  const year = currentYear.value;
  const month = currentMonth.value - 1;
  
  const firstDay = new Date(year, month, 1);
  const lastDay = new Date(year, month + 1, 0);
  const startDate = new Date(firstDay);
  
  const dayOfWeek = firstDay.getDay();
  const daysToMonday = dayOfWeek === 0 ? 6 : dayOfWeek - 1;
  startDate.setDate(startDate.getDate() - daysToMonday);
  
  const weeks: any[][] = [];
  let currentWeek: any[] = [];
  
  for (let i = 0; i < 42; i++) {
    const date = new Date(startDate);
    date.setDate(startDate.getDate() + i);
    
    const year = date.getFullYear();
    const monthStr = String(date.getMonth() + 1).padStart(2, '0');
    const dayStr = String(date.getDate()).padStart(2, '0');
    const localDateStr = `${year}-${monthStr}-${dayStr}`;
    
    const dayInfo = {
      date: localDateStr,
      day: date.getDate(),
      weekday: date.getDay(),
      isCurrentMonth: date.getMonth() === month,
      isToday: localDateStr === todayStr.value
    };
    
    currentWeek.push(dayInfo);
    
    if (currentWeek.length === 7) {
      weeks.push([...currentWeek]);
      currentWeek = [];
    }
  }
  
  return weeks;
});

/** 切换月份，并将头部状态定位到当月今天或每月一日 */
const changeMonth = (delta: number) => {
  const newDate = new Date(currentDate.value);
  newDate.setDate(1);
  newDate.setMonth(newDate.getMonth() + delta);
  currentDate.value = newDate;
  const isTodayMonth = newDate.getFullYear() === new Date().getFullYear()
    && newDate.getMonth() === new Date().getMonth();
  selectedDate.value = isTodayMonth ? todayStr.value : formatDateString(newDate);
  fetchTasks();
};

// 获取任务数据
const fetchTasks = async () => {
  try {
    const result = await getTasks();
    tasks.value = result;
  } catch (error) {
    console.error('获取任务失败:', error);
  }
};

// 根据日期和时间段获取任务
const getTaskByDateAndPart = (date: string, part: string) => {
  return tasks.value.find(task => task.date === date && task.part === part);
};

/**
 * 获取某日合并后的完整任务内容
 * 历史数据中可能同时存在 morning 和 afternoon 两条记录，
 * 新设计统一展示，需要将两部分内容拼接在一起
 */
const getMergedTaskContent = (date: string): string => {
  const morning = getTaskByDateAndPart(date, 'morning')?.task_content?.trim() || '';
  const afternoon = getTaskByDateAndPart(date, 'afternoon')?.task_content?.trim() || '';
  if (morning && afternoon) {
    // 若 morning 已包含 afternoon 内容（历史脏数据），避免重复拼接
    if (morning.includes(afternoon)) {
      return morning;
    }
    return morning + '\n\n' + afternoon;
  }
  return morning || afternoon;
};

/** 选中日期并打开当日任务编辑弹窗 */
const handleDayClick = (day: any) => {
  selectedDate.value = day.date;
  editDate.value = day.date;
  editContent.value = getMergedTaskContent(day.date);
  showEditModal.value = true;
};

// 关闭弹窗
const closeModal = () => {
  showEditModal.value = false;
  editContent.value = '';
};

// 保存任务
const saveTask = async () => {
  try {
    await createTask({
      date: editDate.value,
      part: 'morning',
      task_content: editContent.value,
      task_type: 'completed'
    });
    
    await fetchTasks();
    closeModal();
  } catch (error) {
    console.error('保存任务失败:', error);
  }
};

// 获取星期标签（0=周日, 1=周一 ... 6=周六）
const getWeekdayLabel = (weekday: number): string => {
  const labels = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'];
  return labels[weekday];
};

// 处理汇总点击
const handleSummaryClick = async (date: string) => {
  summaryDate.value = date;
  await loadSummary();
  showSummaryModal.value = true;
};

// 加载周汇总
const loadSummary = async () => {
  try {
    const summary = await getWeekSummary(summaryDate.value);
    summaryContent.value = summary?.summary_content || '';
  } catch (error) {
    console.error('加载汇总失败:', error);
  }
};

// 重新生成周汇总
const handleRegenerateSummary = async () => {
  isRegenerating.value = true;
  try {
    const summary = await regenerateWeekSummary(summaryDate.value);
    summaryContent.value = summary.summary_content || '';
    await fetchTasks();
  } catch (error) {
    console.error('重新生成汇总失败:', error);
    alert('重新生成汇总失败');
  } finally {
    isRegenerating.value = false;
  }
};

// 关闭汇总弹窗
const closeSummaryModal = () => {
  showSummaryModal.value = false;
  summaryContent.value = '';
};

// 保存周汇总
const handleSaveSummary = async () => {
  isSaving.value = true;
  try {
    await saveWeekSummary(summaryDate.value, summaryContent.value);
    alert('周汇总保存成功！');
  } catch (error) {
    console.error('保存汇总失败:', error);
    alert('保存失败');
  } finally {
    isSaving.value = false;
  }
};

// 复制纯文本到剪贴板（降级方案：textarea + execCommand）
const fallbackCopyText = (text: string): boolean => {
  try {
    const textarea = document.createElement('textarea');
    textarea.value = text;
    textarea.style.position = 'fixed';
    textarea.style.opacity = '0';
    document.body.appendChild(textarea);
    textarea.select();
    document.execCommand('copy');
    document.body.removeChild(textarea);
    return true;
  } catch (e) {
    return false;
  }
};

// 将渲染后的 HTML 转为纯文本（保留段落/换行结构）
const htmlToPlainText = (html: string): string => {
  let text = html;
  // 块级结束标签后补换行
  text = text.replace(/<\/(p|div|h[1-6]|li|blockquote|pre|tr|ul|ol|table)>/gi, '\n');
  // <br> 转为换行
  text = text.replace(/<br\s*\/?>/gi, '\n');
  // 去除其余标签
  text = text.replace(/<[^>]+>/g, '');
  // 解码常见 HTML 实体
  text = text
    .replace(/&nbsp;/g, ' ')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&amp;/g, '&')
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'");
  // 合并多余空行并去除首尾空白
  return text.replace(/\n{3,}/g, '\n\n').trim();
};

// 复制渲染后的内容（优先富文本 HTML + 纯文本，降级仅纯文本）
const copyRenderedContent = async (markdown: string): Promise<boolean> => {
  const html = md.render(markdown);
  const plainText = htmlToPlainText(html);

  // 优先：写入 HTML 富文本 + 纯文本（粘贴到富文本环境保留格式）
  if (navigator.clipboard && window.isSecureContext && typeof ClipboardItem !== 'undefined') {
    try {
      await navigator.clipboard.write([
        new ClipboardItem({
          'text/html': new Blob([html], { type: 'text/html' }),
          'text/plain': new Blob([plainText], { type: 'text/plain' }),
        }),
      ]);
      return true;
    } catch (e) {
      // 继续走降级方案
    }
  }
  // 降级：仅复制纯文本
  return fallbackCopyText(plainText);
};

// 复制任务内容（渲染后的格式）
const copyTaskContent = async () => {
  if (!editContent.value.trim()) {
    alert('当前没有可复制的内容');
    return;
  }
  const ok = await copyRenderedContent(editContent.value);
  alert(ok ? '复制成功' : '复制失败');
};

// 复制周汇总内容（渲染后的格式）
const copySummaryContent = async () => {
  if (!summaryContent.value.trim()) {
    alert('当前没有可复制的内容');
    return;
  }
  const ok = await copyRenderedContent(summaryContent.value);
  alert(ok ? '复制成功' : '复制失败');
};

// 获取周数
const getWeekNumber = (day: any) => {
  const date = new Date(day.date);
  const firstDayOfYear = new Date(date.getFullYear(), 0, 1);
  const pastDaysOfYear = (date.getTime() - firstDayOfYear.getTime()) / 86400000;
  return Math.ceil((pastDaysOfYear + firstDayOfYear.getDay() + 1) / 7);
};

// 获取年份百分比
const getYearPercentage = (day: any) => {
  const date = new Date(day.date);
  const startOfYear = new Date(date.getFullYear(), 0, 1);
  const endOfYear = new Date(date.getFullYear(), 11, 31);
  const totalDays = (endOfYear.getTime() - startOfYear.getTime()) / 86400000;
  const pastDays = (date.getTime() - startOfYear.getTime()) / 86400000;
  return Math.round((pastDays / totalDays) * 100);
};

// 组件挂载时加载任务、节假日及日期状态
onMounted(() => {
  initTheme();
  initAuth();
  fetchTasks();
  fetchHolidays();
  fetchDayStatuses();
  setTimeout(() => {
    scrollToToday();
  }, 100);

  todayCheckTimer = window.setInterval(() => {
    const now = new Date();
    const nowStr = getTodayStr();
    if (nowStr === todayStr.value) return;

    todayStr.value = nowStr;

    if (showEditModal.value || showSummaryModal.value || showSettingsModal.value
      || showHolidayManager.value || showStatisticsModal.value) return;

    if (currentYear.value !== now.getFullYear() || currentMonth.value !== now.getMonth() + 1) return;

    currentDate.value = now;
    selectedDate.value = nowStr;
    fetchTasks();
    setTimeout(() => {
      scrollToToday();
    }, 100);
  }, 60000);
});

onBeforeUnmount(() => {
  if (todayCheckTimer !== undefined) {
    clearInterval(todayCheckTimer);
  }
});

// 滚动到当日日期
const scrollToToday = () => {
  const todayElement = document.querySelector('.today');
  if (todayElement) {
    todayElement.scrollIntoView({
      behavior: 'smooth',
      block: 'center'
    });
  }
};

// 导出当月数据到Excel
const exportCurrentMonth = () => {
  const year = currentYear.value;
  const month = currentMonth.value;
  exportMonthData(year, month);
};

// 导出整年数据到Excel
const exportCurrentYear = () => {
  const year = currentYear.value;
  for (let month = 1; month <= 12; month++) {
    exportMonthData(year, month);
  }
};

// 导出指定月份的数据
const exportMonthData = (year: number, month: number) => {
  const weeks = generateMonthWeeks(year, month);
  const worksheetData: any[][] = [];
  
  // 添加表头
  worksheetData.push(['周进度', '周一', '周二', '周三', '周四', '周五', '周六', '周日']);
  
  // 添加每周数据
  weeks.forEach(week => {
    const weekNum = getWeekNumberForDate(new Date(week[0].date));
    const yearPercent = getYearPercentage(week[0]);
    const rowData = [`第${weekNum}周 (${yearPercent}%)`];
    
    week.forEach(day => {
      const merged = getMergedTaskContent(day.date);
      
      let cellContent = '';
      if (merged) {
        cellContent = `${day.date}\n${merged}`;
      } else {
        cellContent = day.date;
      }
      rowData.push(cellContent);
    });
    
    worksheetData.push(rowData);
  });
  
  // 创建工作簿
  const wb = XLSX.utils.book_new();
  const ws = XLSX.utils.aoa_to_sheet(worksheetData);
  
  // 设置列宽
  ws['!cols'] = [
    { wch: 15 },
    { wch: 30 },
    { wch: 30 },
    { wch: 30 },
    { wch: 30 },
    { wch: 30 },
    { wch: 30 },
    { wch: 30 }
  ];
  
  // 添加工作表
  XLSX.utils.book_append_sheet(wb, ws, `${year}年${month}月`);
  
  // 导出文件
  XLSX.writeFile(wb, `工作日历_${year}年${month}月.xlsx`);
};

// 生成指定月份的周数据
const generateMonthWeeks = (year: number, month: number) => {
  const firstDay = new Date(year, month - 1, 1);
  const lastDay = new Date(year, month, 0);
  const startDate = new Date(firstDay);
  
  const dayOfWeek = firstDay.getDay();
  const daysToMonday = dayOfWeek === 0 ? 6 : dayOfWeek - 1;
  startDate.setDate(startDate.getDate() - daysToMonday);
  
  const weeks: any[][] = [];
  let currentWeek: any[] = [];
  
  for (let i = 0; i < 42; i++) {
    const date = new Date(startDate);
    date.setDate(startDate.getDate() + i);
    
    const y = date.getFullYear();
    const m = String(date.getMonth() + 1).padStart(2, '0');
    const d = String(date.getDate()).padStart(2, '0');
    const localDateStr = `${y}-${m}-${d}`;
    
    const dayInfo = {
      date: localDateStr,
      day: date.getDate(),
      weekday: date.getDay(),
      isCurrentMonth: date.getMonth() === month - 1,
      isToday: localDateStr === todayStr.value
    };
    
    currentWeek.push(dayInfo);
    
    if (currentWeek.length === 7) {
      weeks.push([...currentWeek]);
      currentWeek = [];
    }
  }
  
  return weeks;
};

// 根据日期获取周数
const getWeekNumberForDate = (date: Date) => {
  const firstDayOfYear = new Date(date.getFullYear(), 0, 1);
  const pastDaysOfYear = (date.getTime() - firstDayOfYear.getTime()) / 86400000;
  return Math.ceil((pastDaysOfYear + firstDayOfYear.getDay() + 1) / 7);
};
</script>

<style scoped>
.calendar-container {
  width: 100%;
  margin: 0 auto;
  padding: 0;
  font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif;
  position: relative;
  z-index: 1;
}

.calendar-header {
  display: flex;
  justify-content: space-between;
  gap: 20px;
  align-items: center;
  margin-bottom: 30px;
  padding: 20px 30px;
  background: var(--color-bg-header);
  border: 1px solid var(--color-border-header);
  border-radius: 16px;
  backdrop-filter: blur(10px);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.05);
  position: relative;
  z-index: 20;
  overflow: visible;
}

.nav-btn {
  background: linear-gradient(135deg, rgba(var(--color-cyan-rgb), 0.15) 0%, rgba(var(--color-purple-rgb), 0.15) 100%);
  border: 1px solid rgba(var(--color-cyan-rgb), 0.3);
  padding: 12px 16px;
  border-radius: 12px;
  cursor: pointer;
  color: var(--color-accent-cyan);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex;
  align-items: center;
  justify-content: center;
}

.nav-btn:hover {
  background: linear-gradient(135deg, rgba(var(--color-cyan-rgb), 0.3) 0%, rgba(var(--color-purple-rgb), 0.3) 100%);
  border-color: rgba(var(--color-cyan-rgb), 0.6);
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(var(--color-cyan-rgb), 0.3);
}

.nav-btn:active {
  transform: translateY(0);
}

.month-navigation,
.header-actions {
  display: flex;
  align-items: center;
}

.month-navigation {
  gap: 16px;
}

.header-actions {
  gap: 12px;
}

.statistics-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  color: var(--color-accent-green);
  font-size: 13px;
  font-weight: 600;
  white-space: nowrap;
  background: rgba(var(--color-green-rgb), 0.1);
  border: 1px solid rgba(var(--color-green-rgb), 0.3);
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.25s ease;
}

.statistics-btn:hover {
  background: rgba(var(--color-green-rgb), 0.18);
  transform: translateY(-2px);
}

.header-title {
  font-size: 28px;
  font-weight: 700;
  color: var(--color-text-primary);
  letter-spacing: 2px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.header-title .year {
  color: var(--color-accent-cyan);
  text-shadow: 0 0 20px rgba(var(--color-cyan-rgb), 0.5);
}

.header-title .divider {
  color: var(--color-text-muted);
  font-weight: 300;
}

.header-title .month {
  color: var(--color-accent-purple);
  text-shadow: 0 0 20px rgba(var(--color-purple-rgb), 0.5);
}

.week-header {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
}

.week-number-header {
  width: 80px;
  flex-shrink: 0;
  padding: 12px 8px;
  background: linear-gradient(135deg, rgba(var(--color-cyan-rgb), 0.1) 0%, rgba(var(--color-purple-rgb), 0.1) 100%);
  border: 1px solid rgba(var(--color-cyan-rgb), 0.2);
  border-radius: 12px;
  text-align: center;
  font-weight: 600;
  font-size: 13px;
  color: var(--color-accent-cyan);
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.week-number-header .mini {
  font-size: 11px;
  color: rgba(var(--color-cyan-rgb), 0.6);
  font-weight: 400;
}

.week-days-header {
  flex: 1;
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 8px;
  padding-left: 8px;
  min-width: 0;
}

.week-info {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.week-row {
  display: flex;
  align-items: stretch;
}

.week-number {
  width: 80px;
  flex-shrink: 0;
  padding: 12px 8px;
  background: var(--color-bg-task-section);
  border: 1px solid var(--color-border-cell);
  border-radius: 12px;
  text-align: center;
  font-weight: 600;
  color: var(--color-text-primary);
  display: flex;
  flex-direction: column;
  gap: 8px;
  justify-content: center;
  align-items: center;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
}

.week-label {
  font-size: 13px;
}

.progress-bar {
  width: 100%;
  height: 4px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 2px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--color-accent-cyan) 0%, var(--color-accent-purple) 100%);
  border-radius: 2px;
  transition: width 0.5s ease;
}

.year-percentage {
  font-size: 12px;
  color: var(--color-accent-cyan);
  font-weight: 500;
}

.week-days {
  flex: 1;
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 8px;
  padding-left: 8px;
  min-width: 0;
}

.day-cell {
  background: var(--color-bg-cell);
  border: 1px solid var(--color-border-cell);
  border-radius: 16px;
  padding: 12px;
  min-height: 320px;
  max-height: 400px;
  position: relative;
  cursor: pointer;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  backdrop-filter: blur(10px);
  box-shadow: 0 4px 18px rgba(0, 0, 0, 0.35);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.day-cell::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: linear-gradient(90deg, transparent 0%, rgba(var(--color-cyan-rgb), 0.5) 50%, transparent 100%);
  opacity: 0;
  transition: opacity 0.3s ease;
}

.day-cell:hover {
  transform: translateY(-4px);
  box-shadow: 0 16px 48px rgba(var(--color-cyan-rgb), 0.2), 0 8px 24px rgba(0, 0, 0, 0.4);
  border-color: rgba(var(--color-cyan-rgb), 0.4);
}

.day-cell:hover::before {
  opacity: 1;
}

.other-month {
  background: var(--color-bg-other-month);
  border-color: var(--color-border-other-month);
  opacity: var(--color-opacity-other-month);
}

.other-month .day-number {
  opacity: 0.6;
}

.other-month .task-section {
  opacity: 0.5;
}

.other-month .task-placeholder {
  opacity: 0.4;
}

.other-month:hover {
  opacity: 0.7;
}

.today {
  background: var(--color-bg-today);
  border: 2px solid var(--color-border-today);
  box-shadow: 0 0 30px rgba(var(--color-cyan-rgb), 0.3), inset 0 0 20px rgba(var(--color-cyan-rgb), 0.08);
}

.today::after {
  content: '';
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle, rgba(var(--color-cyan-rgb), 0.1) 0%, transparent 60%);
  animation: pulse 3s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 0.5;
    transform: scale(1);
  }
  50% {
    opacity: 1;
    transform: scale(1.1);
  }
}

.weekend {
  border-color: var(--color-border-weekend);
  background: var(--color-bg-weekend);
}

.weekend .weekday-label {
  color: var(--color-text-weekend);
  font-weight: 600;
}

.selected-day {
  outline: 2px solid rgba(var(--color-cyan-rgb), 0.55);
  outline-offset: 2px;
}

/* 日期状态配色：固定色值，避免主题变量映射导致补班与加班同色
   法定节假日=蓝色，补班=橙色，请假=绿色，加班=红色，休息日=黄色，工作日=默认无色 */
.day-cell.status-holiday {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.2), rgba(37, 99, 235, 0.07));
  border-color: rgba(59, 130, 246, 0.5);
  border-left: 3px solid rgba(59, 130, 246, 0.9);
}

.day-cell.status-makeup {
  background: linear-gradient(135deg, rgba(249, 115, 22, 0.18), rgba(234, 88, 12, 0.07));
  border-color: rgba(249, 115, 22, 0.5);
  border-left: 3px solid rgba(249, 115, 22, 0.9);
}

.day-cell.status-leave {
  background: linear-gradient(135deg, rgba(34, 197, 94, 0.18), rgba(16, 185, 129, 0.07));
  border-color: rgba(34, 197, 94, 0.5);
  border-left: 3px solid rgba(34, 197, 94, 0.9);
}

.day-cell.status-overtime {
  background: linear-gradient(135deg, rgba(239, 68, 68, 0.18), rgba(220, 38, 38, 0.07));
  border-color: rgba(239, 68, 68, 0.5);
  border-left: 3px solid rgba(239, 68, 68, 0.9);
}

.day-cell.status-rest {
  background: linear-gradient(135deg, rgba(234, 179, 8, 0.2), rgba(250, 204, 21, 0.08));
  border-color: rgba(234, 179, 8, 0.5);
  border-left: 3px solid rgba(234, 179, 8, 0.9);
}

/* 当天保持原有高亮样式，优先于状态配色 */
.day-cell.today {
  background: var(--color-bg-today);
  border: 2px solid var(--color-border-today);
}

/* 状态切换按钮：嵌在日期行中，居中且不换行 */
.day-status-buttons {
  position: relative;
  z-index: 1;
  display: flex;
  flex: 1 1 auto;
  flex-wrap: nowrap;
  justify-content: center;
  gap: 3px;
  margin: 0 6px;
  min-width: 0;
}

.day-status-btn {
  padding: 1px 6px;
  color: var(--color-text-muted);
  font-size: 10px;
  font-weight: 600;
  line-height: 1.5;
  white-space: nowrap;
  background: rgba(var(--color-cyan-rgb), 0.05);
  border: 1px solid transparent;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
  overflow: hidden;
  text-overflow: ellipsis;
}

.day-status-btn:hover {
  color: var(--color-text-secondary);
  background: rgba(var(--color-cyan-rgb), 0.12);
}

.day-status-btn:disabled {
  cursor: not-allowed;
  opacity: 0.5;
}

/* 状态按钮高亮配色与格子保持一致 */
.day-status-btn.active.opt-workday {
  color: var(--color-text-primary);
  background: rgba(148, 163, 184, 0.2);
  border-color: rgba(148, 163, 184, 0.45);
}

.day-status-btn.active.opt-makeup {
  color: #ea580c;
  background: rgba(249, 115, 22, 0.16);
  border-color: rgba(249, 115, 22, 0.45);
}

.day-status-btn.active.opt-holiday {
  color: #2563eb;
  background: rgba(59, 130, 246, 0.16);
  border-color: rgba(59, 130, 246, 0.45);
}

.day-status-btn.active.opt-leave {
  color: #16a34a;
  background: rgba(34, 197, 94, 0.16);
  border-color: rgba(34, 197, 94, 0.45);
}

.day-status-btn.active.opt-rest {
  color: #ca8a04;
  background: rgba(234, 179, 8, 0.18);
  border-color: rgba(234, 179, 8, 0.5);
}

.day-status-btn.active.opt-overtime {
  color: #dc2626;
  background: rgba(239, 68, 68, 0.16);
  border-color: rgba(239, 68, 68, 0.45);
}

.other-month .day-status-buttons {
  opacity: 0.45;
}

/* 今天的日期行是渐变胶囊背景，按钮改为白色半透明以保证可读性 */
.today .day-status-btn {
  color: rgba(255, 255, 255, 0.9);
  background: rgba(255, 255, 255, 0.16);
}

.today .day-status-btn.active {
  color: #fff;
  background: rgba(255, 255, 255, 0.32);
  border-color: rgba(255, 255, 255, 0.6);
}

.today .weekday-label {
  color: rgba(255, 255, 255, 0.85);
}

.day-number {
  font-weight: 700;
  margin-bottom: 8px;
  position: relative;
  display: flex;
  justify-content: space-between;
  align-items: center;
  z-index: 1;
}

.date-num {
  font-size: 20px;
  color: var(--color-text-primary);
}

.weekday-label {
  font-size: 11px;
  font-weight: 500;
  color: var(--color-text-secondary);
}

.today .day-number {
  background: linear-gradient(135deg, var(--color-accent-cyan) 0%, var(--color-accent-purple) 100%);
  color: white;
  padding: 8px 14px;
  border-radius: 24px;
  margin-bottom: 8px;
  box-shadow: 0 4px 16px rgba(var(--color-cyan-rgb), 0.4);
}

.task-section {
  margin-bottom: 10px;
  padding: 14px;
  border-radius: 12px;
  position: relative;
  z-index: 1;
  max-height: 250px;
  overflow-y: auto;
  flex-shrink: 0;
}

.tasks-wrapper {
  flex: 1;
  overflow-y: auto;
  min-height: 0;
}

.tasks-wrapper::-webkit-scrollbar {
  width: 4px;
}

.tasks-wrapper::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 2px;
}

.tasks-wrapper::-webkit-scrollbar-thumb {
  background: rgba(var(--color-cyan-rgb), 0.3);
  border-radius: 2px;
}

.tasks-wrapper::-webkit-scrollbar-thumb:hover {
  background: rgba(var(--color-cyan-rgb), 0.5);
}

.task-section::-webkit-scrollbar {
  width: 4px;
}

.task-section::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 2px;
}

.task-section::-webkit-scrollbar-thumb {
  background: rgba(var(--color-cyan-rgb), 0.3);
  border-radius: 2px;
}

.task-section::-webkit-scrollbar-thumb:hover {
  background: rgba(var(--color-cyan-rgb), 0.5);
}

.weekend-task {
  background: var(--color-bg-weekend-task);
  border: 1px solid var(--color-border-weekend-task);
}

.task-content {
  font-size: 13px;
  line-height: 1.6;
  text-align: left;
  color: var(--color-text-primary);
  word-break: break-word;
  white-space: pre-wrap;
}

.task-placeholder {
  font-size: 12px;
  color: var(--color-text-muted);
  font-style: normal;
  text-align: left;
  display: flex;
  align-items: center;
  gap: 6px;
}

.summary-btn {
  position: absolute;
  bottom: 12px;
  right: 12px;
  background: linear-gradient(135deg, var(--color-accent-orange) 0%, #d97706 100%);
  color: white;
  padding: 8px 14px;
  border-radius: 10px;
  font-size: 11px;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
  z-index: 2;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(var(--color-orange-rgb), 0.3);
}

.summary-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(var(--color-orange-rgb), 0.4);
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  backdrop-filter: blur(8px);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
  animation: fadeIn 0.2s ease;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

.modal-content {
  background: var(--color-bg-modal);
  border: 1px solid var(--color-border-modal);
  padding: 0;
  border-radius: 20px;
  width: 90%;
  max-width: 900px;
  max-height: 85vh;
  box-shadow: 0 24px 64px rgba(0, 0, 0, 0.5), 0 0 60px rgba(var(--color-cyan-rgb), 0.1);
  overflow: hidden;
  animation: slideUp 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex;
  flex-direction: column;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px) scale(0.95);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 11px 14px;
  border-bottom: 1px solid rgba(var(--color-cyan-rgb), 0.15);
  background: linear-gradient(135deg, rgba(var(--color-cyan-rgb), 0.05) 0%, rgba(var(--color-purple-rgb), 0.05) 100%);
  flex-shrink: 0;
}

.modal-header h3 {
  font-size: 15px;
  font-weight: 700;
  color: var(--color-text-primary);
  margin: 0;
}

.close-btn {
  background: transparent;
  border: none;
  color: var(--color-text-secondary);
  cursor: pointer;
  padding: 4px;
  border-radius: 6px;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
}

.close-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: var(--color-text-primary);
}

.modal-body {
  padding: 20px;
  overflow-y: auto;
  flex: 1;
}

/* ===== 访问密码 PIN 弹窗 ===== */
.pin-modal {
  max-width: 400px;
}

.pin-body {
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.pin-tip {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.6;
}

.pin-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.pin-field label {
  color: var(--color-text-primary);
  font-size: 13px;
  font-weight: 600;
}

.pin-field input {
  padding: 11px 14px;
  font-size: 15px;
  letter-spacing: 4px;
  color: var(--color-text-primary);
  background: var(--color-bg-modal);
  border: 1px solid var(--color-border-cell);
  border-radius: 10px;
  outline: none;
  transition: border-color 0.25s ease;
}

.pin-field input:focus {
  border-color: var(--color-accent-cyan);
  box-shadow: 0 0 0 3px rgba(var(--color-cyan-rgb), 0.15);
}

.pin-primary-btn {
  margin-top: 4px;
  padding: 12px;
  font-size: 14px;
  font-weight: 700;
  color: #fff;
  background: var(--color-accent-cyan);
  border: none;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.25s ease;
}

.pin-primary-btn:hover {
  filter: brightness(1.1);
}

.lock-overlay {
  z-index: 2000;
}

.modal-task-section {
  margin-bottom: 0;
}

.modal-task-section:last-child {
  margin-bottom: 0;
}

.modal-task-section h4 {
  margin-bottom: 16px;
  color: var(--color-text-primary);
  font-size: 15px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 12px;
}

.tag {
  padding: 6px 12px;
  border-radius: 8px;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 1px;
}

.tag.am {
  background: rgba(var(--color-purple-rgb), 0.2);
  color: var(--color-accent-purple);
  border: 1px solid rgba(var(--color-purple-rgb), 0.3);
}

.tag.pm {
  background: rgba(var(--color-cyan-rgb), 0.2);
  color: var(--color-accent-cyan);
  border: 1px solid rgba(var(--color-cyan-rgb), 0.3);
}

.md-editor {
  width: 100%;
  height: 200px;
  border: 1px solid rgba(var(--color-cyan-rgb), 0.2);
  border-radius: 12px;
  overflow: hidden;
  background: rgba(10, 14, 39, 0.6);
}

.md-editor-morning {
  border: 1px solid rgba(var(--color-purple-rgb), 0.4);
  background: linear-gradient(135deg, rgba(var(--color-purple-rgb), 0.1) 0%, rgba(var(--color-purple-rgb), 0.05) 100%);
}

.md-editor-morning :deep(.md-editor-toolbar-wrapper) {
  background: rgba(var(--color-purple-rgb), 0.15);
  border-bottom: 1px solid rgba(var(--color-purple-rgb), 0.2);
}

.md-editor-afternoon {
  border: 1px solid rgba(var(--color-cyan-rgb), 0.4);
  background: linear-gradient(135deg, rgba(var(--color-cyan-rgb), 0.1) 0%, rgba(var(--color-cyan-rgb), 0.05) 100%);
}

.md-editor-afternoon :deep(.md-editor-toolbar-wrapper) {
  background: rgba(var(--color-cyan-rgb), 0.15);
  border-bottom: 1px solid rgba(var(--color-cyan-rgb), 0.2);
}

.md-editor :deep(.md-editor-toolbar-wrapper) {
  background: rgba(26, 31, 58, 0.8);
  border-bottom: 1px solid rgba(var(--color-cyan-rgb), 0.15);
}

.md-editor :deep(.md-editor-toolbar) {
  background: transparent;
}

.md-editor :deep(.md-editor-content) {
  background: rgba(10, 14, 39, 0.4);
  height: calc(100% - 42px);
}

.md-editor :deep(.md-editor-input-wrapper) {
  height: 100%;
}

.md-editor :deep(.md-editor-preview-wrapper) {
  height: 100%;
  overflow-y: auto;
  background: rgba(20, 25, 50, 0.5);
}

.md-editor :deep(.md-editor-preview) {
  padding: 12px;
  height: 100%;
  overflow-y: auto;
  background: transparent;
  color: rgba(255, 255, 255, 0.95);
}

.md-editor :deep(.md-editor-preview h1),
.md-editor :deep(.md-editor-preview h2),
.md-editor :deep(.md-editor-preview h3),
.md-editor :deep(.md-editor-preview h4),
.md-editor :deep(.md-editor-preview h5),
.md-editor :deep(.md-editor-preview h6) {
  color: var(--color-accent-cyan);
  border-bottom: 1px solid rgba(var(--color-cyan-rgb), 0.2);
}

.md-editor :deep(.md-editor-preview code) {
  background: rgba(var(--color-cyan-rgb), 0.1);
  color: var(--color-accent-pink);
  padding: 2px 6px;
  border-radius: 4px;
}

.md-editor :deep(.md-editor-preview pre) {
  background: rgba(0, 0, 0, 0.3);
  padding: 12px;
  border-radius: 8px;
}

.md-editor :deep(.md-editor-preview pre code) {
  background: transparent;
  color: rgba(255, 255, 255, 0.9);
}

.md-editor :deep(.md-editor-preview blockquote) {
  border-left: 4px solid var(--color-accent-cyan);
  background: rgba(var(--color-cyan-rgb), 0.05);
  padding: 8px 12px;
  margin: 8px 0;
  color: rgba(255, 255, 255, 0.85);
}

.md-editor :deep(.md-editor-preview a) {
  color: var(--color-accent-cyan);
}

.md-editor :deep(.md-editor-preview ul),
.md-editor :deep(.md-editor-preview ol) {
  color: rgba(255, 255, 255, 0.9);
}

.md-editor :deep(.md-editor-preview table) {
  border-color: rgba(var(--color-cyan-rgb), 0.3);
}

.md-editor :deep(.md-editor-preview th) {
  background: rgba(var(--color-cyan-rgb), 0.1);
  color: var(--color-accent-cyan);
}

.md-editor :deep(.md-editor-preview td) {
  border-color: rgba(var(--color-cyan-rgb), 0.2);
}

.md-editor :deep(.md-editor-input) {
  background: transparent;
  color: rgba(255, 255, 255, 0.9);
  font-size: 14px;
  line-height: 1.6;
  padding: 12px;
}

.md-editor :deep(.md-editor-input::placeholder) {
  color: rgba(255, 255, 255, 0.3);
}

.md-editor :deep(.md-editor-toolbar-item) {
  color: rgba(255, 255, 255, 0.85);
}

.md-editor :deep(.md-editor-toolbar-item:hover) {
  color: var(--color-accent-cyan);
  background: rgba(var(--color-cyan-rgb), 0.1);
}

.md-editor :deep(.md-editor-fullscreen .md-editor-toolbar-item),
.md-editor :deep(.md-editor-pagefullscreen .md-editor-toolbar-item) {
  color: rgba(0, 0, 0, 0.85) !important;
}

.md-editor :deep(.md-editor-fullscreen .md-editor-toolbar-item:hover),
.md-editor :deep(.md-editor-pagefullscreen .md-editor-toolbar-item:hover) {
  color: var(--color-accent-cyan) !important;
  background: rgba(var(--color-cyan-rgb), 0.15) !important;
}

.md-editor :deep(.md-editor-footer) {
  background: rgba(35, 40, 70, 0.98);
  border-top: 1px solid rgba(var(--color-cyan-rgb), 0.3);
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 12px 16px;
}

.md-editor :deep(.md-editor-footer-item) {
  color: rgba(207, 134, 104, 0.95);
  font-size: 14px;
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 500;
}

.md-editor :deep(.md-editor-footer-item input[type="checkbox"]) {
  width: 20px;
  height: 20px;
  cursor: pointer;
  accent-color: var(--color-accent-cyan);
  background-color: rgba(0, 0, 0, 0.5);
  border: 2px solid rgba(var(--color-cyan-rgb), 0.5);
  border-radius: 4px;
}

.md-editor :deep(.md-editor-footer-item input[type="checkbox"]:checked) {
  accent-color: var(--color-accent-cyan);
  background-color: var(--color-accent-cyan);
  border-color: var(--color-accent-cyan);
  box-shadow: 0 0 12px rgba(var(--color-cyan-rgb), 0.7), inset 0 0 0 2px white;
}

.md-editor :deep(.md-editor-footer-item strong) {
  color: var(--color-accent-cyan);
  font-weight: 700;
}

.md-editor :deep(.md-editor-input-wrapper::-webkit-scrollbar) {
  width: 6px;
}

.md-editor :deep(.md-editor-input-wrapper::-webkit-scrollbar-track) {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 3px;
}

.md-editor :deep(.md-editor-input-wrapper::-webkit-scrollbar-thumb) {
  background: rgba(var(--color-cyan-rgb), 0.4);
  border-radius: 3px;
}

.md-editor :deep(.md-editor-input-wrapper::-webkit-scrollbar-thumb:hover) {
  background: rgba(var(--color-cyan-rgb), 0.6);
}

.md-editor :deep(.md-editor-preview-wrapper::-webkit-scrollbar) {
  width: 6px;
}

.md-editor :deep(.md-editor-preview-wrapper::-webkit-scrollbar-track) {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 3px;
}

.md-editor :deep(.md-editor-preview-wrapper::-webkit-scrollbar-thumb) {
  background: rgba(var(--color-cyan-rgb), 0.4);
  border-radius: 3px;
}

.md-editor :deep(.md-editor-preview-wrapper::-webkit-scrollbar-thumb:hover) {
  background: rgba(var(--color-cyan-rgb), 0.6);
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  padding: 10px 14px;
  border-top: 1px solid rgba(var(--color-cyan-rgb), 0.15);
  flex-shrink: 0;
}

.btn {
  padding: 7px 15px;
  border: none;
  border-radius: 7px;
  cursor: pointer;
  font-size: 12px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: all 0.3s ease;
}

.btn.cancel {
  background: rgba(255, 255, 255, 0.1);
  color: rgba(255, 255, 255, 0.7);
  border: 1px solid rgba(255, 255, 255, 0.15);
}

.btn.cancel:hover {
  background: rgba(255, 255, 255, 0.15);
  color: #fff;
}

.btn.copy {
  background: rgba(var(--color-cyan-rgb), 0.12);
  color: var(--color-accent-cyan);
  border: 1px solid rgba(var(--color-cyan-rgb), 0.3);
}

.btn.copy:hover {
  background: rgba(var(--color-cyan-rgb), 0.22);
}

.btn.save {
  background: linear-gradient(135deg, var(--color-accent-cyan) 0%, var(--color-accent-purple) 100%);
  color: white;
  box-shadow: 0 4px 16px rgba(var(--color-cyan-rgb), 0.3);
}

.btn.save:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(var(--color-cyan-rgb), 0.4);
}

.btn.save:active {
  transform: translateY(0);
}

/* ===== 设置按钮与设置弹窗 ===== */
.lock-btn {
  background: var(--color-nav-btn-bg);
  border: 1px solid var(--color-nav-btn-border);
  padding: 10px 12px;
  border-radius: 10px;
  cursor: pointer;
  color: var(--color-accent-purple);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.lock-btn:hover {
  border-color: var(--color-accent-purple);
  box-shadow: 0 4px 16px rgba(var(--color-purple-rgb), 0.2);
  transform: translateY(-2px);
}

.settings-btn {
  background: var(--color-nav-btn-bg);
  border: 1px solid var(--color-nav-btn-border);
  padding: 10px 12px;
  border-radius: 10px;
  cursor: pointer;
  color: var(--color-accent-cyan);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.settings-btn:hover {
  transform: rotate(45deg);
  border-color: var(--color-accent-cyan);
  box-shadow: 0 4px 16px rgba(var(--color-cyan-rgb), 0.2);
}

.theme-option {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border: 1px solid transparent;
  border-radius: 10px;
  background: transparent;
  cursor: pointer;
  color: var(--color-text-primary);
  transition: all 0.25s ease;
}

.theme-option:hover {
  background: rgba(var(--color-cyan-rgb), 0.08);
}

.theme-option.active {
  background: rgba(var(--color-cyan-rgb), 0.12);
  border-color: rgba(var(--color-cyan-rgb), 0.4);
}

.theme-dot {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  flex-shrink: 0;
  box-shadow: 0 0 0 2px rgba(var(--color-cyan-rgb), 0.2);
}

.theme-dot.night {
  background: linear-gradient(135deg, #0a0e27 0%, #00d4ff 50%, #8b5cf6 100%);
}

.theme-dot.sunny {
  background: linear-gradient(135deg, #f5f7fa 0%, #3b82f6 50%, #f59e0b 100%);
}

.theme-name {
  font-size: 14px;
  font-weight: 600;
  flex: 1;
  text-align: left;
}

.theme-desc {
  font-size: 11px;
  color: var(--color-text-muted);
}

.settings-modal {
  max-width: 680px;
}

.settings-body {
  padding: 22px;
  overflow-y: auto;
}

.settings-section + .settings-section {
  margin-top: 26px;
}

.settings-section h4 {
  margin-bottom: 12px;
  color: var(--color-text-secondary);
  font-size: 13px;
  font-weight: 600;
  letter-spacing: 1px;
}

.settings-theme-grid,
.data-management-grid {
  display: grid;
  gap: 10px;
}

.settings-theme-grid {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.data-management-grid {
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.data-management-btn {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 7px;
  min-height: 88px;
  padding: 15px;
  text-align: left;
  background: rgba(var(--color-cyan-rgb), 0.06);
  border: 1px solid var(--color-border-cell);
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.25s ease;
}

.data-management-btn:hover {
  background: rgba(var(--color-cyan-rgb), 0.12);
  border-color: rgba(var(--color-cyan-rgb), 0.4);
  transform: translateY(-2px);
}

.data-management-btn.holiday {
  background: rgba(var(--color-orange-rgb), 0.08);
  border-color: rgba(var(--color-orange-rgb), 0.28);
}

.data-management-btn.year {
  background: rgba(var(--color-green-rgb), 0.07);
  border-color: rgba(var(--color-green-rgb), 0.25);
}

.management-title {
  color: var(--color-text-primary);
  font-size: 14px;
  font-weight: 700;
}

.management-desc {
  color: var(--color-text-muted);
  font-size: 11px;
  line-height: 1.6;
}

.statistics-modal {
  max-width: 780px;
}

.statistics-year-nav {
  display: flex;
  align-items: center;
  gap: 12px;
}

.statistics-year-nav h3 {
  min-width: 160px;
  text-align: center;
}

.year-nav-btn {
  background: rgba(var(--color-cyan-rgb), 0.08);
  border: 1px solid var(--color-border-cell);
  border-radius: 8px;
  color: var(--color-accent-cyan);
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.25s ease;
}

.year-nav-btn:hover {
  background: rgba(var(--color-cyan-rgb), 0.18);
  border-color: var(--color-accent-cyan);
}

.statistics-body {
  padding: 18px 20px 22px;
  overflow-y: auto;
}

.statistics-tip {
  margin-bottom: 14px;
  color: var(--color-text-muted);
  font-size: 12px;
}

.statistics-table {
  width: 100%;
  border-collapse: collapse;
  overflow: hidden;
  font-size: 13px;
  border: 1px solid var(--color-border-cell);
  border-radius: 10px;
}

.statistics-table th,
.statistics-table td {
  padding: 10px 14px;
  text-align: center;
  border-bottom: 1px solid var(--color-border-cell);
}

.statistics-table th:first-child,
.statistics-table td:first-child {
  text-align: left;
}

.statistics-table th {
  color: var(--color-text-secondary);
  font-weight: 600;
  background: rgba(var(--color-cyan-rgb), 0.08);
}

.statistics-table tbody tr:nth-child(even) {
  background: rgba(var(--color-cyan-rgb), 0.025);
}

.statistics-table tfoot td {
  color: var(--color-accent-cyan);
  font-weight: 700;
  border-bottom: none;
  background: rgba(var(--color-cyan-rgb), 0.07);
}

/* ===== 暖阳主题：Markdown 编辑器浅色适配 ===== */
[data-theme="sunny"] .md-editor {
  background: #ffffff;
  border-color: rgba(59, 130, 246, 0.15);
}

[data-theme="sunny"] .md-editor :deep(.md-editor-toolbar-wrapper) {
  background: #f8fafc;
  border-bottom: 1px solid rgba(59, 130, 246, 0.12);
}

[data-theme="sunny"] .md-editor :deep(.md-editor-content) {
  background: #ffffff;
}

[data-theme="sunny"] .md-editor :deep(.md-editor-preview-wrapper) {
  background: #fafbfc;
}

[data-theme="sunny"] .md-editor :deep(.md-editor-preview) {
  color: #1f2937;
}

[data-theme="sunny"] .md-editor :deep(.md-editor-preview pre) {
  background: #f3f4f6;
}

[data-theme="sunny"] .md-editor :deep(.md-editor-preview pre code) {
  color: #1f2937;
}

[data-theme="sunny"] .md-editor :deep(.md-editor-preview blockquote) {
  background: rgba(59, 130, 246, 0.04);
  color: #4b5563;
}

[data-theme="sunny"] .md-editor :deep(.md-editor-preview ul),
[data-theme="sunny"] .md-editor :deep(.md-editor-preview ol) {
  color: #1f2937;
}

[data-theme="sunny"] .md-editor :deep(.md-editor-input) {
  color: #1f2937;
}

[data-theme="sunny"] .md-editor :deep(.md-editor-input::placeholder) {
  color: #9ca3af;
}

[data-theme="sunny"] .md-editor :deep(.md-editor-toolbar-item) {
  color: #4b5563;
}

[data-theme="sunny"] .md-editor :deep(.md-editor-toolbar-item:hover) {
  color: #3b82f6;
  background: rgba(59, 130, 246, 0.08);
}

[data-theme="sunny"] .md-editor :deep(.md-editor-footer) {
  background: #f8fafc;
  border-top: 1px solid rgba(59, 130, 246, 0.12);
}

[data-theme="sunny"] .md-editor :deep(.md-editor-footer-item) {
  color: #6b7280;
}

[data-theme="sunny"] .md-editor :deep(.md-editor-input-wrapper::-webkit-scrollbar-track),
[data-theme="sunny"] .md-editor :deep(.md-editor-preview-wrapper::-webkit-scrollbar-track) {
  background: #f1f5f9;
}

/* ===== 暖阳主题：卡片浮起阴影（增强层次感） ===== */
[data-theme="sunny"] .calendar-header {
  box-shadow: 0 4px 20px rgba(31, 41, 55, 0.08);
}

[data-theme="sunny"] .day-cell {
  box-shadow: 0 2px 10px rgba(31, 41, 55, 0.06);
}

[data-theme="sunny"] .day-cell:hover {
  box-shadow: 0 10px 28px rgba(31, 41, 55, 0.12);
}

[data-theme="sunny"] .week-number {
  box-shadow: 0 2px 8px rgba(31, 41, 55, 0.05);
}

[data-theme="sunny"] .modal-content {
  box-shadow: 0 24px 64px rgba(31, 41, 55, 0.18);
}
</style>


