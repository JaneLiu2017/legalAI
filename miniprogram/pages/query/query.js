// pages/query/query.js
const app = getApp()

Page({
  data: {
    caseDescription: '',
    result: '',
    error: '',
    loading: false,
    quickQueries: [
      '张三故意伤害李四，将其打成轻伤',
      '王某醉酒驾驶机动车被交警查获',
      '公司无故单方面解除劳动合同',
      '盗窃公私财物，数额较大'
    ]
  },

  onInputChange(e) {
    this.setData({
      caseDescription: e.detail.value,
      error: ''
    })
  },

  useQuickQuery(e) {
    const query = e.currentTarget.dataset.query || e.currentTarget.dataset.item
    this.setData({
      caseDescription: query,
      error: ''
    })
  },

  handleSearch() {
    if (!this.data.caseDescription.trim()) {
      wx.showToast({
        title: '请输入案情描述',
        icon: 'none'
      })
      return
    }

    this.setData({
      loading: true,
      result: '',
      error: ''
    })

    // 保存到查询记录
    this.saveToRecentQueries(this.data.caseDescription)

    // 调用 API
    wx.request({
      url: `${app.globalData.apiBaseUrl}/api/query`,
      method: 'POST',
      data: {
        case_description: this.data.caseDescription
      },
      success: (res) => {
        if (res.data.success) {
          this.setData({
            result: res.data.data
          })
        } else {
          this.setData({
            error: res.data.error || '查询失败，请重试'
          })
        }
      },
      fail: (err) => {
        console.error('查询失败:', err)
        this.setData({
          error: '网络错误，请检查网络连接'
        })
      },
      complete: () => {
        this.setData({
          loading: false
        })
      }
    })
  },

  saveToRecentQueries(query) {
    let queries = wx.getStorageSync('recentQueries') || []

    // 移除重复的查询
    queries = queries.filter(q => q !== query)

    // 添加到开头
    queries.unshift(query)

    // 最多保存10条
    if (queries.length > 10) {
      queries = queries.slice(0, 10)
    }

    wx.setStorageSync('recentQueries', queries)
  }
})
