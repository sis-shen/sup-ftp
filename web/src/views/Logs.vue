<template>
  <div class="logs-container">
    <h2>操作审计日志</h2>

    <!-- 筛选器 -->
    <div class="filters">
      <el-form :inline="true" :model="filterForm">
        <el-form-item label="开始日期">
          <el-date-picker
            v-model="filterForm.startDate"
            type="date"
            placeholder="选择日期"
          />
        </el-form-item>
        <el-form-item label="结束日期">
          <el-date-picker
            v-model="filterForm.endDate"
            type="date"
            placeholder="选择日期"
          />
        </el-form-item>
        <el-form-item label="操作类型">
          <el-select v-model="filterForm.actionType" placeholder="全部" clearable>
            <el-option label="全部" value="" />
            <el-option label="登录" value="login" />
            <el-option label="上传" value="upload" />
            <el-option label="下载" value="download" />
            <el-option label="删除" value="delete" />
            <el-option label="重命名" value="rename" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
          <el-button :icon="Download" @click="handleExport">导出</el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 日志表格 -->
    <el-table
      :data="logs"
      v-loading="loading"
      style="width: 100%"
    >
      <el-table-column label="时间" prop="created_at" width="180">
        <template #default="{ row }">
          {{ formatDate(row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作类型" prop="action" width="120">
        <template #default="{ row }">
          <el-tag :type="getActionType(row.action)">
            {{ getActionLabel(row.action) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="资源类型" prop="resource_type" width="120" />
      <el-table-column label="IP地址" prop="ip_address" width="140" />
      <el-table-column label="状态" prop="status" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status === 'success' ? 'success' : 'danger'">
            {{ row.status === 'success' ? '成功' : '失败' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="详情" prop="details" min-width="200">
        <template #default="{ row }">
          {{ formatDetails(row.details) }}
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <div class="pagination">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :total="total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { logAPI } from '../api/log'
import { Search, Download } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const logs = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

const filterForm = reactive({
  startDate: '',
  endDate: '',
  actionType: ''
})

onMounted(() => {
  fetchLogs()
})

const fetchLogs = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      limit: pageSize.value
    }

    if (filterForm.startDate) {
      params.start_date = new Date(filterForm.startDate).toISOString()
    }
    if (filterForm.endDate) {
      params.end_date = new Date(filterForm.endDate).toISOString()
    }
    if (filterForm.actionType) {
      params.action_type = filterForm.actionType
    }

    const response = await logAPI.query(params)
    logs.value = response.logs
    total.value = response.total
  } catch (error) {
    console.error('Fetch logs error:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  currentPage.value = 1
  fetchLogs()
}

const handleReset = () => {
  filterForm.startDate = ''
  filterForm.endDate = ''
  filterForm.actionType = ''
  currentPage.value = 1
  fetchLogs()
}

const handleExport = async () => {
  try {
    const params = {
      format: 'csv'
    }

    if (filterForm.startDate) {
      params.start_date = new Date(filterForm.startDate).toISOString()
    }
    if (filterForm.endDate) {
      params.end_date = new Date(filterForm.endDate).toISOString()
    }
    if (filterForm.actionType) {
      params.action_type = filterForm.actionType
    }

    const blob = await logAPI.export(params)
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = 'audit_logs.csv'
    link.click()
    window.URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (error) {
    console.error('Export error:', error)
    ElMessage.error('导出失败')
  }
}

const handleSizeChange = (size) => {
  pageSize.value = size
  fetchLogs()
}

const handleCurrentChange = (page) => {
  currentPage.value = page
  fetchLogs()
}

const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

const getActionType = (action) => {
  const types = {
    login: 'success',
    logout: 'info',
    upload: 'primary',
    download: 'success',
    delete: 'danger',
    rename: 'warning'
  }
  return types[action] || 'info'
}

const getActionLabel = (action) => {
  const labels = {
    login: '登录',
    logout: '登出',
    register: '注册',
    upload: '上传',
    download: '下载',
    delete: '删除',
    rename: '重命名',
    create_directory: '创建目录',
    delete_directory: '删除目录'
  }
  return labels[action] || action
}

const formatDetails = (details) => {
  if (!details || typeof details !== 'object') return ''
  return Object.entries(details)
    .map(([key, value]) => `${key}: ${value}`)
    .join(', ')
}
</script>

<style scoped>
.logs-container {
  background: white;
  border-radius: 8px;
  padding: 20px;
}

h2 {
  margin-bottom: 20px;
  color: #333;
}

.filters {
  margin-bottom: 20px;
  padding: 20px;
  background: #f5f5f5;
  border-radius: 4px;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}
</style>
