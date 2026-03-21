// pages/feedback/feedback.js
const app = getApp()

Page({
  data: {
    userCase: '',
    question: '',
    contact: '',
    loading: false,
    submitted: false,
    faqExpanded: [false, false, false]
  },

  onLoad() {
    // 自动填入上一次查询的案情（如果有）
    const lastQuery = wx.getStorageSync('lastQuery')
    if (lastQuery) {
      this.setData({
        userCase: lastQuery
      })
    }
  },

  onCaseChange(e) {
    this.setData({
      userCase: e.detail.value
    })
  },

  onQuestionChange(e) {
    this.setData({
      question: e.detail.value
    })
  },

  onContactChange(e) {
    this.setData({
      contact: e.detail.value
    })
  },

  toggleFaq(e) {
    const index = e.currentTarget.dataset.index
    const faqExpanded = [...this.data.faqExpanded]
    faqExpanded[index] = !faqExpanded[index]
    this.setData({
      faqExpanded
    })
  },

  handleSubmit() {
    if (!this.data.question.trim()) {
      wx.showToast({
        title: '请填写问题描述',
        icon: 'none'
      })
      return
    }

    this.setData({
      loading: true
    })

    // 调用 API 提交反馈
    wx.request({
      url: `${app.globalData.apiBaseUrl}/api/feedback`,
      method: 'POST',
      data: {
        user_case: this.data.userCase,
        user_question: this.data.question,
        contact: this.data.contact
      },
      success: (res) => {
        if (res.data.success) {
          this.setData({
            submitted: true
          })
          wx.showToast({
            title: '提交成功',
            icon: 'success'
          })
        } else {
          wx.showToast({
            title: res.data.message || '提交失败',
            icon: 'none'
          })
        }
      },
      fail: (err) => {
        console.error('提交失败:', err)
        wx.showToast({
          title: '网络错误，请重试',
          icon: 'none'
        })
      },
      complete: () => {
        this.setData({
          loading: false
        })
      }
    })
  }
})
