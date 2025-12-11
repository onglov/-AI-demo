<template>
	<view class="container">
		<!-- 顶部导航 -->
		<view class="header">
			<text class="header-title">人民医院</text>
			<view class="header-right">
				<image src="/static/icons/more.png" class="header-icon" mode="widthFix" />
				<image src="/static/icons/setting.png" class="header-icon" mode="widthFix" />
			</view>
		</view>

		<!-- 快速办理区 -->
		<view class="quick-section">
			<text class="section-title">快速办理</text>
			<view class="quick-item" v-for="(item, index) in quickList" :key="index">
				<image :src="item.icon" class="quick-icon" mode="widthFix" />
				<view class="quick-text">
					<text class="quick-title">{{ item.title }}</text>
					<text class="quick-desc">{{ item.desc }}</text>
				</view>
				<image src="/static/icons/2.png" class="arrow-icon" mode="widthFix" />
			</view>
		</view>

		<!-- 常用功能区 -->
		<view class="common-section">
			<text class="section-title">常用功能</text>
			<view class="common-content">
				<!-- 门诊功能（展开后显示标题） -->
				<view class="function-group" v-if="showAll">
					<text class="group-title">门诊功能</text>
				</view>
				<!-- 门诊功能列表（初始显示前4个） -->
				<view class="function-list">
					<view 
						class="function-item" 
						v-for="(item, index) in outpatientList" 
						:key="index"
						v-show="!showAll ? index < 4 : true"
						@click="handleFunctionClick(item)"
					>
						<image :src="item.icon" class="function-icon" mode="widthFix" />
						<text class="function-name">{{ item.name }}</text>
					</view>
				</view>

				<!-- 住院功能（仅展开后显示） -->
				<view class="function-group" v-if="showAll">
					<text class="group-title">住院功能</text>
				</view>
				<view class="function-list" v-if="showAll">
					<view 
						class="function-item" 
						v-for="(item, index) in inpatientList" 
						:key="index"
					>
						<image :src="item.icon" class="function-icon" mode="widthFix" />
						<text class="function-name">{{ item.name }}</text>
					</view>
				</view>

				<!-- 全部按钮（初始显示） -->
				<view class="all-btn" v-if="!showAll" @click="toggleShowAll">
					<image src="/static/icons/all.png" class="all-icon" mode="widthFix" />
					<text class="all-text">全部</text>
				</view>
			</view>
		</view>

		<!-- 底部TabBar（绑定跳转事件） -->
		<view class="tabbar">
			<view class="tabbar-item" v-for="(item, index) in tabList" :key="index" @click="index === 1 ? goToPerson() : ''">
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
				showAll: false,
				quickList: [
					{ icon: '/static/icons/guahao1.png', title: '在线挂号', desc: '实时查看医生情况' },
					{ icon: '/static/icons/1.png', title: '门诊缴费', desc: '快速缴费不排队' },
					{ icon: '/static/icons/4.png', title: '住院服务', desc: '省心省力安心养病' }
				],
				outpatientList: [
					{ icon: '/static/icons/5.png', name: 'AI导诊' , url: 'https://www.deepseek.com'},
					{ icon: '/static/icons/6.png', name: '添加就诊人' },
					{ icon: '/static/icons/8.png', name: '在线挂号' },
					{ icon: '/static/icons/9.png', name: '报告查询' },
					{ icon: '/static/icons/10.png', name: '问卷调查' },
					{ icon: '/static/icons/11.png', name: '电子票夹' }
				],
				inpatientList: [
					{ icon: '/static/icons/12.png', name: '住院日清单' },
					{ icon: '/static/icons/13.png', name: '住院缴费' },
					{ icon: '/static/icons/14.png', name: '住院人信息' }
				],
				tabList: [
					{ icon: '/static/icons/15.png', text: '院内服务' },
					{ icon: '/static/icons/17.png', text: '个人中心' }
				]
			}
		},
		methods: {
			// 展开功能列表
			handleFunctionClick(item) {
			        // 判断点击的是否是 AI导诊（或者判断有没有 url 属性）
			        if (item.name === 'AI导诊' && item.url) {
			            // 跳转到 webview 页面，并把 url 作为参数传过去
			            // 注意：你需要先创建一个 pages/webview/webview 页面（见下一步）
			            uni.navigateTo({
			                url: `/pages/ai/ai?url=${encodeURIComponent(item.url)}`
			            });
			        } else {
			            // 处理其他点击，比如提示开发中
			            uni.showToast({
			                title: '功能开发中',
			                icon: 'none'
			            });
			        }
			    },
			toggleShowAll() {
				this.showAll = true;
			}, // 关键：添加逗号分隔方法
			// 跳转到个人中心
			goToPerson() {
				uni.navigateTo({
					url: "/pages/person/person" // 关键：移除非法分号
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
	.quick-section {
		background-color: #ffffff;
		margin: 0 32rpx 32rpx;
		border-radius: 12rpx;
	}
	.section-title {
		display: block;
		padding: 32rpx;
		font-size: 32rpx;
		font-weight: bold;
		color: #333333;
	}
	.quick-item {
		display: flex;
		align-items: center;
		padding: 0 32rpx 32rpx;
		border-bottom: 1rpx solid #eeeeee;
	}
	.quick-item:last-child {
		border-bottom: none;
	}
	.quick-icon {
		width: 64rpx;
		height: 64rpx;
		margin-right: 24rpx;
	}
	.quick-text {
		flex: 1;
	}
	.quick-title {
		font-size: 32rpx;
		font-weight: 500;
		color: #333;
	}
	.quick-desc {
		font-size: 24rpx;
		color: #999;
		margin-top: 8rpx;
		display: block;
	}
	.arrow-icon {
		width: 32rpx;
		height: 32rpx;
	}
	.common-section {
		background-color: #ffffff;
		margin: 0 32rpx;
		border-radius: 12rpx;
		margin-bottom: 32rpx;
	}
	.common-content {
		padding: 0 32rpx 32rpx;
	}
	.function-group {
		margin-bottom: 16rpx;
	}
	.group-title {
		font-size: 28rpx;
		color: #61c7a9;
		display: block;
	}
	.function-list {
		display: flex;
		flex-wrap: wrap;
		justify-content: flex-start;
		margin-bottom: 16rpx;
	}
	.function-item {
		width: 25%;
		display: flex;
		flex-direction: column;
		align-items: center;
		margin-bottom: 32rpx;
	}
	.function-icon {
		width: 64rpx;
		height: 64rpx;
		margin-bottom: 12rpx;
	}
	.function-name {
		font-size: 24rpx;
		color: #333;
	}
	.all-btn {
		display: flex;
		align-items: center;
		justify-content: center;
		flex-direction: column;
		padding: 16rpx 0;
	}
	.all-icon {
		width: 64rpx;
		height: 64rpx;
		margin-bottom: 12rpx;
	}
	.all-text {
		font-size: 24rpx;
		color: #666;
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
	.tabbar-item {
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
		color: #999;
	}
</style>