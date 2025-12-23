import { defineStore } from 'pinia'
import { fileAPI } from '../api/file'
import { directoryAPI } from '../api/directory'
import { ElMessage } from 'element-plus'

export const useFileStore = defineStore('file', {
  state: () => ({
    files: [],
    directories: [],
    currentPath: '/',
    currentDirId: null,
    selectedFiles: [],
    loading: false
  }),

  actions: {
    // 获取文件和目录列表
    async fetchFiles(params = {}) {
      this.loading = true
      try {
        // 同时获取文件列表和目录列表
        const [fileResponse, dirResponse] = await Promise.all([
          fileAPI.list({
            path: this.currentPath,
            parent_dir_id: this.currentDirId,
            ...params
          }),
          this.currentDirId
            ? directoryAPI.list(this.currentDirId)
            : directoryAPI.tree()
        ])

        this.files = fileResponse.files
        this.currentPath = fileResponse.current_path

        // 处理目录数据
        if (this.currentDirId && dirResponse.subdirs) {
          this.directories = dirResponse.subdirs
        } else if (dirResponse.tree) {
          this.directories = dirResponse.tree
        } else {
          this.directories = []
        }

        return { files: fileResponse, directories: dirResponse }
      } catch (error) {
        console.error('Fetch files error:', error)
        return null
      } finally {
        this.loading = false
      }
    },

    // 上传文件
    async uploadFile(file, onProgress) {
      const formData = new FormData()
      formData.append('file', file)
      if (this.currentDirId) {
        formData.append('parent_dir_id', this.currentDirId)
      }

      try {
        const response = await fileAPI.upload(formData, onProgress)
        ElMessage.success('文件上传成功')
        await this.fetchFiles()
        return response
      } catch (error) {
        console.error('Upload error:', error)
        ElMessage.error('文件上传失败')
        return null
      }
    },

    // 下载文件
    async downloadFile(file) {
      try {
        const blob = await fileAPI.download(file.id)
        const url = window.URL.createObjectURL(blob)
        const link = document.createElement('a')
        link.href = url
        link.download = file.filename
        link.click()
        window.URL.revokeObjectURL(url)
        ElMessage.success('开始下载')
      } catch (error) {
        console.error('Download error:', error)
        ElMessage.error('下载失败')
      }
    },

    // 删除文件
    async deleteFiles(fileIds) {
      try {
        await fileAPI.delete(fileIds)
        ElMessage.success('删除成功')
        await this.fetchFiles()
        this.selectedFiles = []
      } catch (error) {
        console.error('Delete error:', error)
        ElMessage.error('删除失败')
      }
    },

    // 重命名文件
    async renameFile(fileId, newName) {
      try {
        await fileAPI.rename(fileId, newName)
        ElMessage.success('重命名成功')
        await this.fetchFiles()
      } catch (error) {
        console.error('Rename error:', error)
        ElMessage.error('重命名失败')
      }
    },

    // 搜索文件
    async searchFiles(keyword, filters = {}) {
      try {
        const response = await fileAPI.search({
          keyword,
          ...filters
        })
        this.files = response.results
        return response
      } catch (error) {
        console.error('Search error:', error)
        return null
      }
    },

    // 设置当前目录
    setCurrentDir(dirId, path) {
      this.currentDirId = dirId
      this.currentPath = path
    },

    // 选择文件
    toggleFileSelection(file) {
      const index = this.selectedFiles.findIndex(f => f.id === file.id)
      if (index > -1) {
        this.selectedFiles.splice(index, 1)
      } else {
        this.selectedFiles.push(file)
      }
    },

    // 清空选择
    clearSelection() {
      this.selectedFiles = []
    }
  }
})
