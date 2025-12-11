<template>
  <div class="files-container">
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

    <!-- 文件列表 -->
    <el-table
      :data="fileStore.files"
      style="width: 100%"
      v-loading="fileStore.loading"
      @selection-change="handleSelectionChange"
    >
      <el-table-column type="selection" width="55" />
      <el-table-column label="文件名" prop="filename">
        <template #default="{ row }">
          <div class="file-name">
            <el-icon><Document /></el-icon>
            <span>{{ row.filename }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="大小" prop="file_size_human" width="120" />
      <el-table-column label="类型" prop="file_type" width="150" />
      <el-table-column label="修改时间" prop="updated_at" width="180">
        <template #default="{ row }">
          {{ formatDate(row.updated_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button size="small" :icon="Download" @click="handleDownload(row)">
            下载
          </el-button>
          <el-button size="small" :icon="Edit" @click="handleRename(row)">
            重命名
          </el-button>
          <el-button size="small" type="danger" :icon="Delete" @click="handleDelete(row)">
            删除
          </el-button>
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
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useFileStore } from '../store/file'
import { directoryAPI } from '../api/directory'
import {
  Upload, FolderAdd, Delete, Refresh, Search, Document, Download, Edit, UploadFilled
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const fileStore = useFileStore()

const showUploadDialog = ref(false)
const showCreateDirDialog = ref(false)
const showRenameDialog = ref(false)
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
    fileStore.searchFiles(searchKeyword.value)
  } else {
    refreshFiles()
  }
}

const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}
</script>

<style scoped>
.files-container {
  background: white;
  border-radius: 8px;
  padding: 20px;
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
