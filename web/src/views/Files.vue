<template>
  <div class="files-container">
    <!-- 面包屑导航 -->
    <div class="breadcrumb" v-if="fileStore.currentPath !== '/'">
      <el-breadcrumb separator="/">
        <el-breadcrumb-item @click="goToRoot" style="cursor: pointer">
          根目录
        </el-breadcrumb-item>
        <el-breadcrumb-item v-for="(segment, index) in pathSegments" :key="index">
          {{ segment }}
        </el-breadcrumb-item>
      </el-breadcrumb>
    </div>

    <!-- 工具栏 -->
    <div class="toolbar">
      <div class="toolbar-left">
        <el-button type="primary" :icon="Upload" @click="showUploadDialog = true">
          上传文件
        </el-button>
        <el-button :icon="FolderAdd" @click="showCreateDirDialog = true">
          新建文件夹
        </el-button>
        <el-button
          :icon="Delete"
          :disabled="fileStore.selectedFiles.length === 0"
          @click="handleDeleteSelected"
        >
          删除
        </el-button>
        <el-button :icon="Refresh" @click="refreshFiles">刷新</el-button>
        <el-button :icon="Filter" @click="toggleFilterPanel">
          {{ showFilterPanel ? '隐藏过滤器' : '显示过滤器' }}
        </el-button>
      </div>
      <div class="toolbar-right">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索文件"
          :prefix-icon="Search"
          style="width: 300px"
          @keyup.enter="handleSearch"
        >
          <template #append>
            <el-button :icon="Search" @click="handleSearch" />
          </template>
        </el-input>
      </div>
    </div>

    <!-- 过滤面板 -->
    <el-collapse-transition>
      <div v-show="showFilterPanel" class="filter-panel">
        <el-form :model="filterForm" label-width="80px" inline>
          <el-form-item label="文件类型">
            <el-select
              v-model="filterForm.fileType"
              placeholder="全部类型"
              clearable
              style="width: 150px"
            >
              <el-option label="全部" value="" />
              <el-option label="图片" value="image" />
              <el-option label="文档" value="document" />
              <el-option label="视频" value="video" />
              <el-option label="音频" value="audio" />
              <el-option label="压缩包" value="archive" />
              <el-option label="代码" value="code" />
              <el-option label="其他" value="other" />
            </el-select>
          </el-form-item>

          <el-form-item label="文件大小">
            <el-select
              v-model="filterForm.sizeRange"
              placeholder="全部大小"
              clearable
              style="width: 150px"
            >
              <el-option label="全部" value="" />
              <el-option label="小于 1MB" value="0-1048576" />
              <el-option label="1MB - 10MB" value="1048576-10485760" />
              <el-option label="10MB - 100MB" value="10485760-104857600" />
              <el-option label="大于 100MB" value="104857600-" />
            </el-select>
          </el-form-item>

          <el-form-item label="修改时间">
            <el-date-picker
              v-model="filterForm.dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              style="width: 280px"
              value-format="YYYY-MM-DD"
            />
          </el-form-item>

          <el-form-item label="权限">
            <el-select
              v-model="filterForm.permissions"
              placeholder="全部权限"
              clearable
              style="width: 150px"
            >
              <el-option label="全部" value="" />
              <el-option label="可读" value="r" />
              <el-option label="可写" value="w" />
              <el-option label="可删除" value="d" />
              <el-option label="完全权限" value="rwd" />
            </el-select>
          </el-form-item>

          <el-form-item>
            <el-button type="primary" @click="applyFilters">应用过滤</el-button>
            <el-button @click="resetFilters">重置</el-button>
          </el-form-item>
        </el-form>
      </div>
    </el-collapse-transition>

    <!-- 文件列表 -->
    <el-table
      :data="[...fileStore.directories, ...fileStore.files]"
      style="width: 100%"
      v-loading="fileStore.loading"
      @selection-change="handleSelectionChange"
      :row-key="getRowKey"
    >
      <el-table-column type="selection" width="55" :selectable="isSelectable" />
      <el-table-column label="名称" prop="filename">
        <template #default="{ row }">
          <div class="file-name" @click="handleItemClick(row)" style="cursor: pointer">
            <el-icon v-if="row.dirname || row.label">
              <Folder />
            </el-icon>
            <el-icon v-else>
              <Document />
            </el-icon>
            <span>{{ row.dirname || row.label || row.filename }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="大小" width="120">
        <template #default="{ row }">
          {{ row.file_size_human || '-' }}
        </template>
      </el-table-column>
      <el-table-column label="类型" width="150">
        <template #default="{ row }">
          {{ (row.dirname || row.label) ? '文件夹' : row.file_type }}
        </template>
      </el-table-column>
      <el-table-column label="权限" width="100">
        <template #default="{ row }">
          <el-tag v-if="row.permissions" size="small" type="info">
            {{ row.permissions }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="修改时间" width="180">
        <template #default="{ row }">
          {{ formatDate(row.updated_at || row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="280" fixed="right">
        <template #default="{ row }">
          <template v-if="!row.dirname && !row.label">
            <el-button
              size="small"
              :icon="Download"
              @click="handleDownload(row)"
              :disabled="!row.can_read">
              下载
            </el-button>
            <el-button
              size="small"
              :icon="Edit"
              @click="handleRename(row)"
              :disabled="!row.can_write">
              重命名
            </el-button>
            <el-button
              size="small"
              @click="handlePermissions(row)">
              权限
            </el-button>
            <el-button
              size="small"
              type="danger"
              :icon="Delete"
              @click="handleDelete(row)"
              :disabled="!row.can_delete">
              删除
            </el-button>
          </template>
          <template v-else>
            <el-button
              size="small"
              @click="handlePermissions(row)">
              权限
            </el-button>
            <el-button
              size="small"
              type="danger"
              :icon="Delete"
              @click="handleDeleteDir(row)"
              :disabled="!row.can_delete">
              删除
            </el-button>
          </template>
        </template>
      </el-table-column>
    </el-table>

    <!-- 上传对话框 -->
    <el-dialog v-model="showUploadDialog" title="上传文件" width="500px">
      <el-upload
        drag
        :auto-upload="false"
        :on-change="handleFileChange"
        :file-list="fileList"
      >
        <el-icon class="el-icon--upload"><upload-filled /></el-icon>
        <div class="el-upload__text">
          拖拽文件到此处或<em>点击上传</em>
        </div>
      </el-upload>
      <template #footer>
        <el-button @click="showUploadDialog = false">取消</el-button>
        <el-button type="primary" @click="handleUpload" :loading="uploading">
          确定上传
        </el-button>
      </template>
    </el-dialog>

    <!-- 新建文件夹对话框 -->
    <el-dialog v-model="showCreateDirDialog" title="新建文件夹" width="400px">
      <el-form :model="dirForm" :rules="dirRules" ref="dirFormRef">
        <el-form-item label="文件夹名称" prop="dirname">
          <el-input v-model="dirForm.dirname" placeholder="请输入文件夹名称" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDirDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreateDir">确定</el-button>
      </template>
    </el-dialog>

    <!-- 重命名对话框 -->
    <el-dialog v-model="showRenameDialog" title="重命名" width="400px">
      <el-form :model="renameForm" :rules="renameRules" ref="renameFormRef">
        <el-form-item label="新文件名" prop="newName">
          <el-input v-model="renameForm.newName" placeholder="请输入新文件名" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showRenameDialog = false">取消</el-button>
        <el-button type="primary" @click="handleRenameConfirm">确定</el-button>
      </template>
    </el-dialog>

    <!-- 权限管理对话框 -->
    <el-dialog v-model="showPermissionsDialog" title="权限管理" width="500px">
      <el-form :model="permissionsForm" label-width="100px">
        <el-form-item label="文件/目录">
          <el-input :value="permissionsForm.name" disabled />
        </el-form-item>
        <el-form-item label="权限设置">
          <el-checkbox-group v-model="permissionsForm.permissions">
            <el-checkbox label="r">读取权限（可查看/下载）</el-checkbox>
            <el-checkbox label="w">写入权限（可修改/重命名）</el-checkbox>
            <el-checkbox label="d">删除权限（可删除）</el-checkbox>
          </el-checkbox-group>
        </el-form-item>
        <el-form-item label="公开">
          <el-switch v-model="permissionsForm.isPublic" />
          <span style="margin-left: 10px; color: #909399; font-size: 12px;">
            开启后，其他用户也可以访问（功能预留）
          </span>
        </el-form-item>
        <el-alert
          title="权限说明"
          type="info"
          :closable="false"
          style="margin-top: 10px">
          <ul style="margin: 0; padding-left: 20px;">
            <li>读取权限：允许查看和下载文件</li>
            <li>写入权限：允许修改和重命名</li>
            <li>删除权限：允许删除文件/目录</li>
          </ul>
        </el-alert>
      </el-form>
      <template #footer>
        <el-button @click="showPermissionsDialog = false">取消</el-button>
        <el-button type="primary" @click="handlePermissionsConfirm">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useFileStore } from '../store/file'
import { directoryAPI } from '../api/directory'
import { fileAPI } from '../api/file'
import {
  Upload, FolderAdd, Delete, Refresh, Search, Document, Download, Edit, UploadFilled, Folder, Filter
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const fileStore = useFileStore()

// 计算路径分段
const pathSegments = computed(() => {
  if (!fileStore.currentPath || fileStore.currentPath === '/') {
    return []
  }
  return fileStore.currentPath.split('/').filter(s => s)
})

const showUploadDialog = ref(false)
const showCreateDirDialog = ref(false)
const showRenameDialog = ref(false)
const showPermissionsDialog = ref(false)
const showFilterPanel = ref(false)
const uploading = ref(false)
const fileList = ref([])
const searchKeyword = ref('')

const dirFormRef = ref(null)
const renameFormRef = ref(null)

const dirForm = reactive({
  dirname: ''
})

const renameForm = reactive({
  fileId: null,
  newName: ''
})

const permissionsForm = reactive({
  id: null,
  name: '',
  type: '', // 'file' or 'dir'
  permissions: ['r', 'w', 'd'],
  isPublic: false
})

const filterForm = reactive({
  fileType: '',
  sizeRange: '',
  dateRange: null,
  permissions: ''
})

const dirRules = {
  dirname: [
    { required: true, message: '请输入文件夹名称', trigger: 'blur' }
  ]
}

const renameRules = {
  newName: [
    { required: true, message: '请输入新文件名', trigger: 'blur' }
  ]
}

onMounted(() => {
  fileStore.fetchFiles()
})

const refreshFiles = () => {
  fileStore.fetchFiles()
}

// 为每一行生成唯一的key
const getRowKey = (row) => {
  // 目录使用 'dir-' 前缀，文件使用 'file-' 前缀
  if (row.dirname || row.label) {
    return `dir-${row.id}`
  } else {
    return `file-${row.id}`
  }
}

// 只允许选择文件，不允许选择目录
const isSelectable = (row) => {
  return !row.dirname && !row.label
}

const handleFileChange = (file) => {
  fileList.value = [file]
}

const handleUpload = async () => {
  if (fileList.value.length === 0) {
    ElMessage.warning('请选择文件')
    return
  }

  uploading.value = true
  try {
    const file = fileList.value[0].raw
    await fileStore.uploadFile(file, (progressEvent) => {
      const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total)
      console.log('Upload progress:', percent)
    })
    showUploadDialog.value = false
    fileList.value = []
  } finally {
    uploading.value = false
  }
}

const handleCreateDir = async () => {
  if (!dirFormRef.value) return

  await dirFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        await directoryAPI.create({
          dirname: dirForm.dirname,
          parent_id: fileStore.currentDirId
        })
        ElMessage.success('文件夹创建成功')
        showCreateDirDialog.value = false
        dirForm.dirname = ''
        refreshFiles()
      } catch (error) {
        console.error('Create dir error:', error)
      }
    }
  })
}

const handleDownload = (file) => {
  fileStore.downloadFile(file)
}

const handleRename = (file) => {
  renameForm.fileId = file.id
  renameForm.newName = file.filename
  showRenameDialog.value = true
}

const handleRenameConfirm = async () => {
  if (!renameFormRef.value) return

  await renameFormRef.value.validate(async (valid) => {
    if (valid) {
      await fileStore.renameFile(renameForm.fileId, renameForm.newName)
      showRenameDialog.value = false
    }
  })
}

const handleDelete = async (file) => {
  try {
    await ElMessageBox.confirm('确定要删除该文件吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await fileStore.deleteFiles([file.id])
  } catch (error) {
    // 取消操作
  }
}

const handleDeleteSelected = async () => {
  try {
    await ElMessageBox.confirm(
      `确定要删除选中的 ${fileStore.selectedFiles.length} 个文件吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    const fileIds = fileStore.selectedFiles.map(f => f.id)
    await fileStore.deleteFiles(fileIds)
  } catch (error) {
    // 取消操作
  }
}

const handleSelectionChange = (selection) => {
  fileStore.selectedFiles = selection
}

const handleSearch = () => {
  if (searchKeyword.value) {
    applyFilters()
  } else {
    refreshFiles()
  }
}

const toggleFilterPanel = () => {
  showFilterPanel.value = !showFilterPanel.value
}

const applyFilters = async () => {
  const filters = {}

  // 文件类型过滤
  if (filterForm.fileType) {
    filters.type = filterForm.fileType
  }

  // 文件大小过滤
  if (filterForm.sizeRange) {
    const [min, max] = filterForm.sizeRange.split('-')
    if (min) filters.min_size = parseInt(min)
    if (max) filters.max_size = parseInt(max)
  }

  // 日期范围过滤
  if (filterForm.dateRange && filterForm.dateRange.length === 2) {
    filters.start_date = filterForm.dateRange[0]
    filters.end_date = filterForm.dateRange[1]
  }

  // 应用搜索和过滤
  if (searchKeyword.value || Object.keys(filters).length > 0) {
    await fileStore.searchFiles(searchKeyword.value || '', filters)

    // 权限过滤在前端进行（后端不支持）
    if (filterForm.permissions) {
      fileStore.files = fileStore.files.filter(file => {
        if (filterForm.permissions === 'rwd') {
          return file.permissions === 'rwd'
        } else {
          return file.permissions && file.permissions.includes(filterForm.permissions)
        }
      })
    }
  } else {
    refreshFiles()
  }
}

const resetFilters = () => {
  filterForm.fileType = ''
  filterForm.sizeRange = ''
  filterForm.dateRange = null
  filterForm.permissions = ''
  searchKeyword.value = ''
  refreshFiles()
}

const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

const handleItemClick = (item) => {
  // 如果是目录，进入该目录
  if (item.dirname || item.label) {
    fileStore.setCurrentDir(item.id, item.path)
    fileStore.fetchFiles()
  }
  // 如果是文件，不做任何操作（或者可以预览）
}

const handleDeleteDir = async (dir) => {
  try {
    await ElMessageBox.confirm('确定要删除该文件夹吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    console.log('Deleting directory:', dir)
    await directoryAPI.delete(dir.id)
    ElMessage.success('删除成功')
    refreshFiles()
  } catch (error) {
    if (error === 'cancel') {
      console.log('User cancelled deletion')
    } else {
      console.error('Delete dir error:', error)
      ElMessage.error(error.response?.data?.error || '删除失败')
    }
  }
}

const goToRoot = () => {
  fileStore.setCurrentDir(null, '/')
  fileStore.fetchFiles()
}

const handlePermissions = (item) => {
  // 设置权限表单数据
  permissionsForm.id = item.id

  if (item.dirname || item.label) {
    // 目录
    permissionsForm.name = item.dirname || item.label
    permissionsForm.type = 'dir'
  } else {
    // 文件
    permissionsForm.name = item.filename
    permissionsForm.type = 'file'
  }

  // 设置现有权限
  if (item.permissions) {
    permissionsForm.permissions = item.permissions.split('')
  } else {
    permissionsForm.permissions = ['r', 'w', 'd']
  }

  permissionsForm.isPublic = item.is_public || false

  showPermissionsDialog.value = true
}

const handlePermissionsConfirm = async () => {
  try {
    const permissions = permissionsForm.permissions.join('')

    if (permissionsForm.type === 'file') {
      await fileAPI.updatePermissions(
        permissionsForm.id,
        permissions,
        permissionsForm.isPublic
      )
    } else {
      await directoryAPI.updatePermissions(
        permissionsForm.id,
        permissions,
        permissionsForm.isPublic
      )
    }

    ElMessage.success('权限更新成功')
    showPermissionsDialog.value = false
    refreshFiles()
  } catch (error) {
    console.error('Update permissions error:', error)
    ElMessage.error(error.response?.data?.error || '权限更新失败')
  }
}
</script>

<style scoped>
.files-container {
  background: white;
  border-radius: 8px;
  padding: 20px;
}

.breadcrumb {
  margin-bottom: 15px;
  padding: 10px;
  background: #f5f7fa;
  border-radius: 4px;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  margin-bottom: 20px;
}

.toolbar-left {
  display: flex;
  gap: 10px;
}

.toolbar-right {
  display: flex;
  gap: 10px;
}

.filter-panel {
  background: #f5f7fa;
  border-radius: 4px;
  padding: 15px;
  margin-bottom: 20px;
  border: 1px solid #e4e7ed;
}

.filter-panel .el-form-item {
  margin-bottom: 10px;
}

.file-name {
  display: flex;
  align-items: center;
  gap: 8px;
}

.el-icon--upload {
  font-size: 67px;
  color: #c0c4cc;
  margin: 40px 0 16px;
  line-height: 50px;
}

.el-upload__text {
  color: #606266;
  font-size: 14px;
  text-align: center;
}

.el-upload__text em {
  color: #409eff;
  font-style: normal;
}
</style>
