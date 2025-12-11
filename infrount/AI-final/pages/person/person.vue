<template>
	<view class="container">
		<!-- 顶部导航 -->
		<view class="header">
			<image src="/static/icons/back.png" class="header-back" mode="widthFix" />
			<text class="header-title">个人中心</text>
			<view class="header-right">
				<image src="/static/icons/more.png" class="header-icon" mode="widthFix" />
				<image src="/static/icons/setting.png" class="header-icon" mode="widthFix" />
			</view>
		</view>

		<!-- 头像+办卡按钮区 -->
		<view class="profile-wrap">
			<image src="/static/icons/avatar.png" class="avatar" mode="widthFix" />
			<button class="card-btn" hover-class="none">初次使用，请办卡/绑卡</button>
		</view>

		<!-- 功能列表区 -->
		<view class="func-list">
			<view class="func-item" v-for="(item, index) in funcList" :key="index">
				<image :src="item.icon" class="func-icon" mode="widthFix" />
				<text class="func-text">{{ item.name }}</text>
			</view>
		</view>

		<!-- 底部TabBar（修正引号+逻辑） -->
		<view class="tabbar">
			<view class="tab-item" v-for="(item, index) in tabList" :key="index" @click="index === 0 ? goToIndex() : ''">
				<image :src="item.icon" class="tab-icon" mode="widthFix" />
				<text class="tab-text">{{ item.text }}</text>
			</view>
		</view>
	</view>
</template>

<script>
	export default {
		data() {
			return {
				funcList: [
					{ icon: '/static/icons/19.png', name: '挂号记录' },
					{ icon: '/static/icons/1.png', name: '门诊缴费记录' },
					{ icon: '/static/icons/13.png', name: '住院缴费记录' },
					{ icon: '/static/icons/18.png', name: '我的收藏' },
				],
				tabList: [
					{ icon: '/static/icons/15.png', text: '院内服务' },
					{ icon: '/static/icons/17.png', text: '个人中心' }
				]
			}
		},
		methods: {
			// 跳转到首页（院内服务）
			goToIndex() {
				uni.navigateTo({
					url: "/pages/index/index"
				});
			}
		}
	}
</script>

<style>
	.container {
		background-color: #f5f5f5;
		min-height: 100vh;
		padding-bottom: 100rpx;
	}
	.header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		height: 88rpx;
		background-color: #61c7a9;
		padding: 0 32rpx;
	}
	.header-back {
		width: 48rpx;
		height: 48rpx;
	}
	.header-title {
		font-size: 36rpx;
		color: #ffffff;
		font-weight: 500;
	}
	.header-right {
		display: flex;
	}
	.header-icon {
		width: 48rpx;
		height: 48rpx;
		margin-left: 32rpx;
	}
	.profile-wrap {
		background-color: #ffffff;
		padding: 40rpx 0;
		text-align: center;
	}
	.avatar {
		width: 120rpx;
		height: 120rpx;
		margin-bottom: 24rpx;
		border-radius: 50%;
	}
	.card-btn {
		width: 60%;
		height: 88rpx;
		line-height: 88rpx;
		text-align: center;
		background-color: #fff;
		border: 2rpx solid #61c7a9;
		color: #61c7a9;
		font-size: 32rpx;
		border-radius: 12rpx;
		padding: 0;
	}
	.func-list {
		display: flex;
		flex-wrap: wrap;
		justify-content: space-around;
		background-color: #ffffff;
		margin: 32rpx;
		padding: 32rpx 0;
		border-radius: 12rpx;
	}
	.func-item {
		width: 25%;
		display: flex;
		flex-direction: column;
		align-items: center;
		margin-bottom: 40rpx;
	}
	.func-icon {
		width: 64rpx;
		height: 64rpx;
		margin-bottom: 12rpx;
	}
	.func-text {
		font-size: 24rpx;
		color: #333333;
	}
	.tabbar {
		display: flex;
		justify-content: space-around;
		align-items: center;
		height: 98rpx;
		background-color: #ffffff;
		border-top: 1rpx solid #eeeeee;
		position: fixed;
		bottom: 0;
		left: 0;
		right: 0;
		z-index: 999;
	}
	.tab-item {
		display: flex;
		flex-direction: column;
		align-items: center;
	}
	.tab-icon {
		width: 48rpx;
		height: 48rpx;
		margin-bottom: 8rpx;
	}
	.tab-text {
		font-size: 24rpx;
		color: #999999;
	}
</style>