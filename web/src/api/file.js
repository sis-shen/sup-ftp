import request from '../utils/request'

export const fileAPI = {
  // 获取文件列表
  list(params) {
    return request({
      url: '/api/files/list',
      method: 'get',
      params
    })
  },

  // 上传文件
  upload(formData, onProgress) {
    return request({
      url: '/api/files/upload',
      method: 'post',
      data: formData,
      headers: {
        'Content-Type': 'multipart/form-data'
      },
      onUploadProgress: onProgress
    })
  },

  // 下载文件
  download(fileId) {
    return request({
      url: `/api/files/download/${fileId}`,
      method: 'get',
      responseType: 'blob'
    })
  },

  // 删除文件
  delete(fileIds) {
    return request({
      url: '/api/files/delete',
      method: 'delete',
      data: { file_ids: fileIds }
    })
  },

  // 重命名文件
  rename(fileId, newName) {
    return request({
      url: '/api/files/rename',
      method: 'put',
      data: { file_id: fileId, new_name: newName }
    })
  },

  // 搜索文件
  search(params) {
    return request({
      url: '/api/files/search',
      method: 'get',
      params
    })
  },

  // 获取文件详情
  getInfo(fileId) {
    return request({
      url: `/api/files/info/${fileId}`,
      method: 'get'
    })
  },

  // 更新文件权限
  updatePermissions(fileId, permissions, isPublic) {
    return request({
      url: `/api/files/permissions/${fileId}`,
      method: 'put',
      data: {
        permissions,
        is_public: isPublic
      }
    })
  }
}
