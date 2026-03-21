// pages/index/index.js
Page({
  data: {
    recentQueries: []
  },

  onLoad() {
    this.loadRecentQueries();
  },

  onShow() {
    // 每次显示页面时刷新查询记录
    this.loadRecentQueries();
  },

  loadRecentQueries() {
    const queries = wx.getStorageSync('recentQueries') || [];
    this.setData({
      recentQueries: queries.slice(0, 5)  // 只显示最近5条
    });
  },

  navigateToQuery() {
    wx.switchTab({
      url: '/pages/query/query'
    });
  },

  navigateToFeedback() {
    wx.switchTab({
      url: '/pages/feedback/feedback'
    });
  }
})
