<template>
	<view class="container">
		<view class="mask" v-if="showDrawer" @click="closeDrawer"></view>
		
		<view class="drawer" :class="{ 'show': showDrawer }">
			<view class="drawer-header">
				<text class="d-title">历史对话</text>
				<view class="close-btn" @click="closeDrawer">×</view>
			</view>

			<scroll-view scroll-y="true" class="history-list">
				<view v-for="(item, index) in historySessions" :key="item.id" class="history-item"
					:class="{ active: currentSessionId === item.id }" @click="loadSession(item.id)">
					<text class="h-title">{{ item.title }}</text>
					<text class="h-time">{{ formatTime(item.timestamp) }}</text>
					<view class="delete-btn" @click.stop="deleteSession(item.id)">🗑️</view>
				</view>
			</scroll-view>

			<view class="drawer-footer">
				<button class="new-chat-btn" @click="handleNewChat">＋ 开启新对话</button>
			</view>
		</view>

		<view class="header">
			<view class="icon-btn menu" @click="openDrawer">
				<text class="iconfont">≡</text>
			</view>
			<text class="title">AI 智能问诊</text>
			<view class="icon-btn add" @click="handleNewChat">
				<text class="iconfont">＋</text>
			</view>
		</view>

		<scroll-view class="chat-area" scroll-y="true" :scroll-top="scrollTop" :scroll-with-animation="true">
			<view class="message-list">
				<view v-if="chatlist.length === 0" class="empty-welcome">
					<view class="w-icon">🏥</view>
					<text class="w-text">您好，我是您的AI健康助手</text>
					<text class="w-sub">请描述您的症状，我会为您提供参考建议。</text>
				</view>

				<view v-for="(msg, index) in chatlist" :key="index" :class="['message-row', msg.role]">
					<view class="avatar" :class="msg.role">
						<text v-if="msg.role === 'user'">我</text>
						<text v-else>AI</text>
					</view>

					<view class="content-wrapper">
						<view v-if="msg.role === 'assistant' && msg.reasoning" class="reasoning-box">
							<view class="reasoning-header" @click="toggleCollapse(msg)">
								<view class="rh-left">
									<text class="r-icon spin" v-if="msg.isThinking">⏳</text>
									<text class="r-icon" v-else>💡</text>
									<text class="r-title">深度思考过程</text>
								</view>
								<text class="r-arrow" :class="{ rotate: !msg.isCollapsed }">▼</text>
							</view>
							<view v-if="!msg.isCollapsed" class="reasoning-body markdown-body">
								<text>{{ msg.reasoning }}</text>
								<text v-if="msg.isThinking" class="cursor">|</text>
							</view>
						</view>

						<view class="bubble" :class="msg.role">
							<view v-if="msg.role === 'assistant'" class="markdown-body"
								v-html="renderMarkdown(msg.content)"></view>
							<text v-else>{{ msg.content }}</text>
							<view v-if="msg.isStreaming && !msg.isThinking" class="cursor">|</view>
						</view>
					</view>
				</view>
				<view style="height: 40rpx;"></view>
			</view>
		</scroll-view>

		<view class="footer">
			<view class="feature-toggles">
				<view class="toggle-chip" :class="{ active: deepthink === 1 }" @click="deepThink">
					<text class="t-icon">🧠</text> 深度思考
				</view>
				<view class="toggle-chip" :class="{ active: search === 1 }" @click="webSearch">
					<text class="t-icon">🌐</text> 联网搜索
				</view>
			</view>

			<view class="input-container">
				<input class="main-input" v-model="query" placeholder="请详细描述您的症状..." confirm-type="send"
					@confirm="sendQuery" placeholder-style="color:#999" />
				<view class="send-btn" @click="sendQuery" :class="{ active: query || isStreaming }">
					<text>↑</text>
				</view>
			</view>
		</view>

		<movable-area class="drag-area">
			<movable-view class="drag-view" :x="moveX" :y="moveY" direction="all" :inertia="true">
				<view class="fab-container">

					<view class="fab-menu-box" :class="{ show: showFabMenu }">
						<view class="fab-item" v-for="(item, index) in fabContent" :key="index"
							@click.stop="triggerFabItem(index)">
							<text class="fab-item-text">{{ item.text }}</text>
						</view>
					</view>

					<view class="fab-main-btn" @click.stop="toggleFab" :class="{ active: showFabMenu }">
						<text class="fab-icon" :class="{ rotate: showFabMenu }">＋</text>
					</view>

				</view>
			</movable-view>
		</movable-area>

	</view>
</template>

<script>
	// 引入 Markdown 解析库，用于将 AI 返回的 markdown 文本转为 HTML
	import MarkdownIt from 'markdown-it';

	export default {
		data() {
			return {
				// --- 悬浮按钮 (FAB) 配置 ---
				moveX: 300, // 初始 X 坐标
				moveY: 500, // 初始 Y 坐标
				showFabMenu: false, // 菜单是否展开
				fabContent: [{
						text: '新对话',
						action: 'new'
					},
					{
						text: '历史记录',
						action: 'history'
					},
					{
						text: '清空当前',
						action: 'clear'
					},
					// [新增] 回到主页配置项
					{
						text: '回到主页',
						action: 'home'
					}
				],

				// --- 核心业务数据 ---
				showDrawer: false, // 侧边栏开关
				currentSessionId: null, // 当前会话ID (用于数据库索引)
				historySessions: [], // 历史会话列表
				chatlist: [], // 当前屏幕显示的消息数组

				// --- 输入与配置 ---
				query: '', // 用户输入内容
				deepthink: 1, // 深度思考开关 (1开 0关)
				search: 0, // 联网搜索开关 (1开 0关)
				isStreaming: false, // 是否正在接收流式数据
				scrollTop: 0, // 聊天区滚动条位置

				// --- 工具实例 ---
				md: null // Markdown 解析器实例
			}
		},
		onLoad() {
			// 1. 初始化 Markdown 解析器，配置支持 HTML 和换行
			try {
				this.md = new MarkdownIt({
					html: true,
					breaks: true,
					linkify: true
				});
			} catch (e) {
				console.error("Markdown 初始化失败", e);
			}

			// 2. 动态计算 FAB 初始位置 (放置在屏幕右下角)
			const sys = uni.getSystemInfoSync();
			this.moveX = sys.windowWidth - 90; // 屏幕宽 - 按钮宽及边距
			this.moveY = sys.windowHeight - 180; // 屏幕高 - 底部预留

			// 3. 从本地存储加载历史记录
			this.loadAllHistoryFromDB();
			
			// 4. 如果没有历史记录，初始化一个新会话；否则加载最近一条
			if (this.historySessions.length === 0) {
				this.createNewSessionId();
			} else {
				this.loadSession(this.historySessions[0].id);
			}
		},
		// 监听物理返回键 (Android)
		onBackPress() {
			// 优先级 1: 如果悬浮菜单打开，先关闭菜单
			if (this.showFabMenu) {
				this.showFabMenu = false;
				return true; // 阻止默认返回
			}
			// 优先级 2: 如果侧边栏打开，先关闭侧边栏
			if (this.showDrawer) {
				this.closeDrawer();
				return true;
			}
			return false; // 执行默认返回 (退出应用或返回上一页)
		},
		methods: {
			/* ===========================
			   功能块 1：悬浮按钮逻辑
			   =========================== */
			
			// 切换菜单展开/收起
			toggleFab() {
				this.showFabMenu = !this.showFabMenu;
			},
			
			// 点击菜单项的处理逻辑
			triggerFabItem(index) {
				const item = this.fabContent[index];
				this.showFabMenu = false; // 点击后自动关闭菜单

				if (item.action === 'new') {
					this.handleNewChat(); // 开启新对话
				} else if (item.action === 'history') {
					this.openDrawer(); // 打开历史记录
				} else if (item.action === 'clear') {
					// 清空当前确认弹窗
					uni.showModal({
						title: '确认',
						content: '确定要清空当前屏幕的对话吗？',
						success: (res) => {
							if (res.confirm) {
								this.chatlist = [];
								this.saveToDB();
							}
						}
					})
				} 
				// [新增] 回到主页逻辑
				else if (item.action === 'home') {
					// 提示：
					// 1. 如果你的主页是 TabBar 页面 (底部有导航栏)，请使用 uni.switchTab
					// 2. 如果是普通页面，使用 uni.reLaunch 关闭所有页面打开首页
					uni.reLaunch({
						url: '/pages/index/index', // <--- 请在此处修改为你实际的主页路径
						fail: (err) => {
							console.log("跳转失败，可能是路径不对或目标是TabBar页面", err);
							// 如果失败，尝试 switchTab
							uni.switchTab({ url: '/pages/index/index' });
						}
					});
				}
			},

			/* ===========================
			   功能块 2：数据库与会话管理
			   说明：使用 uni.setStorageSync 模拟本地数据库
			   =========================== */
			
			// 读取：从本地存储获取所有会话
			loadAllHistoryFromDB() {
				const saved = uni.getStorageSync('chat_history_db');
				if (saved) this.historySessions = JSON.parse(saved);
			},
			
			// 保存：将当前会话状态写入本地存储
			saveToDB() {
				if (!this.currentSessionId) return;
				
				// 查找当前会话在数组中的位置
				const index = this.historySessions.findIndex(item => item.id === this.currentSessionId);
				
				// 自动生成标题：取第一条消息的前15个字
				let title = '新问诊';
				if (this.chatlist.length > 0) {
					title = this.chatlist[0].content.substring(0, 15);
				}
				
				// 构建数据对象
				const sessionData = {
					id: this.currentSessionId,
					title: title,
					timestamp: new Date().getTime(),
					messages: this.chatlist
				};
				
				// 更新或插入 (unshift 保证最新会话在最前)
				if (index !== -1) {
					this.historySessions.splice(index, 1, sessionData);
				} else {
					this.historySessions.unshift(sessionData);
				}
				
				// 写入磁盘
				uni.setStorageSync('chat_history_db', JSON.stringify(this.historySessions));
			},
			
			// 切换：加载指定 ID 的会话
			loadSession(id) {
				const session = this.historySessions.find(item => item.id === id);
				if (session) {
					this.currentSessionId = session.id;
					this.chatlist = session.messages;
					this.closeDrawer();
					this.scrollToBottom();
				}
			},
			
			// 删除：移除指定会话
			deleteSession(id) {
				const index = this.historySessions.findIndex(item => item.id === id);
				if (index !== -1) {
					this.historySessions.splice(index, 1);
					uni.setStorageSync('chat_history_db', JSON.stringify(this.historySessions));
					// 如果删除的是当前正在看的，重置为新对话
					if (id === this.currentSessionId) this.handleNewChat();
				}
			},
			
			// 辅助：生成唯一 ID
			createNewSessionId() {
				this.currentSessionId = 'session_' + new Date().getTime();
				this.chatlist = [];
			},
			
			// 辅助：开启新对话流程
			handleNewChat() {
				if (this.chatlist.length > 0) this.saveToDB(); // 切走前保存旧的
				this.createNewSessionId();
				this.closeDrawer();
			},

			/* ===========================
			   功能块 3：网络请求与流式处理
			   说明：核心 AI 对话逻辑
			   =========================== */
			async sendQuery() {
				const message = this.query.trim();
				// 校验：空消息或正在输出时不发送
				if (!message || this.isStreaming) return;

				// 1. UI更新：清空输入框，消息上屏
				this.query = '';
				this.chatlist.push({
					role: 'user',
					content: message
				});
				// 2. 预置 AI 消息占位 (包含思考状态)
				this.chatlist.push({
					role: 'assistant',
					content: '',
					reasoning: '',
					isThinking: this.deepthink === 1,
					isCollapsed: false,
					isStreaming: true
				});

				this.isStreaming = true;
				this.scrollToBottom();
				this.saveToDB(); // 用户发消息后立即保存

				try {
					const currentMsg = this.chatlist[this.chatlist.length - 1];
					// #ifdef H5
					// 使用 Fetch API 发起流式请求
					const response = await fetch('http://localhost:8000/api/chat', {
						method: 'POST',
						headers: {
							'Content-Type': 'application/json'
						},
						body: JSON.stringify({
							message: message,
							// 上下文：排除刚 push 的那条空消息
							history: this.chatlist.slice(0, -1).map(m => ({
								role: m.role,
								content: m.content
							})),
							enable_thinking: this.deepthink === 1,
							enable_search: this.search === 1
						})
					});
					
					// 处理流式数据
					const reader = response.body.getReader();
					const decoder = new TextDecoder();
					let buffer = '';
					
					while (true) {
						const { done, value } = await reader.read();
						if (done) break;
						
						// 解码二进制流
						const chunk = decoder.decode(value, { stream: true });
						buffer += chunk;
						const lines = buffer.split('\n');
						buffer = lines.pop(); // 保留最后一行不完整的数据
						
						for (const line of lines) {
							if (!line.trim()) continue;
							try {
								const data = JSON.parse(line);
								
								// 逻辑分支 A: 接收到思考过程
								if (data.type === 'reasoning') {
									currentMsg.reasoning += data.content;
									currentMsg.isThinking = true;
								} 
								// 逻辑分支 B: 接收到正式回复
								else if (data.type === 'answer') {
									if (currentMsg.isThinking) {
										currentMsg.isThinking = false; // 结束思考
										currentMsg.isCollapsed = true; // 自动收起思考框
									}
									currentMsg.content += data.content;
								}
								this.scrollToBottom(); // 实时滚动
							} catch (e) {
								// 忽略 JSON 解析错误（通常是心跳包或空行）
							}
						}
					}
					// #endif
				} catch (e) {
					console.error(e);
					this.chatlist[this.chatlist.length - 1].content += "\n[网络错误，请检查后端服务]";
				} finally {
					// 结束状态处理
					this.isStreaming = false;
					if (this.chatlist.length > 0) {
						const lastMsg = this.chatlist[this.chatlist.length - 1];
						if (lastMsg.role === 'assistant') {
							lastMsg.isStreaming = false; // 移除光标
							lastMsg.isThinking = false;
						}
					}
					this.scrollToBottom();
					this.saveToDB(); // 对话结束再次保存
				}
			},

			/* ===========================
			   功能块 4：UI 辅助函数
			   =========================== */
			openDrawer() {
				this.showDrawer = true;
			},
			closeDrawer() {
				this.showDrawer = false;
			},
			formatTime(timestamp) {
				const date = new Date(timestamp);
				return `${date.getMonth()+1}-${date.getDate()} ${date.getHours()}:${date.getMinutes()}`;
			},
			renderMarkdown(text) {
				return this.md ? this.md.render(text || '') : text;
			},
			scrollToBottom() {
				this.$nextTick(() => {
					this.scrollTop += 10000; // 滚动到一个足够大的数值
					// 延时微调，确保 DOM 更新后再滚一次
					setTimeout(() => this.scrollTop += 1, 50);
				});
			},
			toggleCollapse(msg) {
				msg.isCollapsed = !msg.isCollapsed;
				this.$forceUpdate(); // 强制更新视图
			},
			deepThink() {
				this.deepthink = this.deepthink === 0 ? 1 : 0;
			},
			webSearch() {
				this.search = this.search === 0 ? 1 : 0;
			}
		}
	}
</script>

<style lang="scss">
	/* 定义全局变量 */
	$primary-blue: #2B65D9;
	$bg-gray: #F7F8FA;

	page {
		background-color: $bg-gray;
	}

	.container {
		display: flex;
		flex-direction: column;
		height: 100vh;
		background-color: $bg-gray;
	}

	/* === 悬浮按钮 (FAB) 样式 === */
	/* 1. 拖动区域覆盖全屏，设置 pointer-events: none 允许点击穿透到底层页面 */
	.drag-area {
		position: fixed;
		top: 0;
		left: 0;
		width: 100%;
		height: 100%;
		z-index: 900;
		pointer-events: none;
	}

	/* 2. 按钮本身设置 pointer-events: auto 恢复点击事件 */
	.drag-view {
		width: 140rpx;
		height: auto;
		pointer-events: auto;
	}

	/* 3. 容器：垂直反向排列，使菜单项从按钮上方弹出 */
	.fab-container {
		display: flex;
		flex-direction: column-reverse;
		align-items: center;
		padding-bottom: 20rpx;
	}

	/* 主按钮样式 */
	.fab-main-btn {
		width: 110rpx;
		height: 110rpx;
		background: linear-gradient(135deg, #2B65D9, #1E4BB5);
		border-radius: 50%;
		display: flex;
		align-items: center;
		justify-content: center;
		box-shadow: 0 8rpx 20rpx rgba(43, 101, 217, 0.4);
		transition: transform 0.2s;

		&.active {
			transform: scale(0.95); /* 点击缩放反馈 */
		}
	}

	.fab-icon {
		color: #fff;
		font-size: 60rpx;
		font-weight: 300;
		transition: transform 0.3s;

		&.rotate {
			transform: rotate(45deg); /* 菜单打开时旋转成 X */
		}
	}

	/* 菜单列表容器 */
	.fab-menu-box {
		display: flex;
		flex-direction: column-reverse;
		gap: 24rpx;
		margin-bottom: 24rpx;
		opacity: 0;
		transform: translateY(20rpx) scale(0.8);
		pointer-events: none;
		transition: all 0.3s cubic-bezier(0.4, 1.6, 0.4, 0.8); /* 弹性动画 */

		&.show {
			opacity: 1;
			transform: translateY(0) scale(1);
			pointer-events: auto;
		}
	}

	/* 单个菜单项 */
	.fab-item {
		background: #fff;
		color: $primary-blue;
		padding: 12rpx 30rpx;
		border-radius: 40rpx;
		box-shadow: 0 4rpx 12rpx rgba(0, 0, 0, 0.15);

		&:active {
			background: #f0f0f0;
		}
	}

	.fab-item-text {
		font-size: 26rpx;
		font-weight: bold;
	}

	/* === 聊天界面样式 === */
	.header {
		height: 88rpx;
		padding-top: var(--status-bar-height);
		display: flex;
		align-items: center;
		justify-content: space-between;
		padding: 0 30rpx;
		background: #fff;
		box-shadow: 0 2rpx 10rpx rgba(0, 0, 0, 0.02);
		z-index: 100;
	}

	.title {
		font-size: 34rpx;
		font-weight: 600;
		color: #1d2129;
	}

	.icon-btn {
		padding: 10rpx;
		color: #333;

		&.menu {
			font-size: 40rpx;
		}

		&.add {
			font-size: 40rpx;
			color: $primary-blue;
		}
	}

	.chat-area {
		flex: 1;
		height: 0;
		width: 100%;
		background-color: $bg-gray;
	}

	.message-list {
		padding: 30rpx;
		padding-bottom: 60rpx;
	}

	/* 欢迎页样式 */
	.empty-welcome {
		margin-top: 120rpx;
		display: flex;
		flex-direction: column;
		align-items: center;
		color: #86909C;

		.w-icon {
			font-size: 80rpx;
			margin-bottom: 20rpx;
		}

		.w-text {
			font-size: 32rpx;
			font-weight: bold;
			color: #1D2129;
			margin-bottom: 10rpx;
		}

		.w-sub {
			font-size: 26rpx;
		}
	}

	.message-row {
		display: flex;
		margin-bottom: 40rpx;
		gap: 20rpx;

		&.user {
			flex-direction: row-reverse; /* 用户消息靠右 */
		}

		&.assistant {
			flex-direction: row; /* AI 消息靠左 */
		}
	}

	.avatar {
		width: 72rpx;
		height: 72rpx;
		border-radius: 50%;
		display: flex;
		align-items: center;
		justify-content: center;
		font-size: 24rpx;
		font-weight: bold;
		flex-shrink: 0;

		&.user {
			background: #333;
			color: #fff;
		}

		&.assistant {
			background: $primary-blue;
			color: #fff;
		}
	}

	.content-wrapper {
		max-width: 75%;
		display: flex;
		flex-direction: column;
		gap: 12rpx;
		align-items: flex-start;

		.user & {
			align-items: flex-end;
		}
	}

	/* 气泡样式 */
	.bubble {
		padding: 20rpx 28rpx;
		border-radius: 20rpx;
		font-size: 30rpx;
		line-height: 1.6;
		position: relative;
		box-shadow: 0 2rpx 6rpx rgba(0, 0, 0, 0.03);

		&.user {
			background-color: $primary-blue;
			color: #fff;
			border-top-right-radius: 4rpx;
		}

		&.assistant {
			background-color: #fff;
			color: #1d2129;
			border-top-left-radius: 4rpx;
		}
	}

	/* 深度思考框样式 */
	.reasoning-box {
		width: 100%;
		background: #F2F3F5;
		border-radius: 12rpx;
		border: 1px solid #E5E6EB;
		overflow: hidden;
	}

	.reasoning-header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		padding: 12rpx 20rpx;
		background: #fff;
		border-bottom: 1px solid #f2f3f5;

		.rh-left {
			display: flex;
			align-items: center;
			gap: 10rpx;
		}

		.r-title {
			font-size: 24rpx;
			color: #4E5969;
			font-weight: 600;
		}

		.r-icon {
			font-size: 24rpx;
		}

		.r-arrow {
			font-size: 20rpx;
			color: #86909C;
			transition: transform 0.3s;
		}

		.r-arrow.rotate {
			transform: rotate(-90deg);
		}

		.spin {
			animation: spin 1.5s linear infinite;
			display: inline-block;
		}
	}

	@keyframes spin {
		100% {
			transform: rotate(360deg);
		}
	}

	.reasoning-body {
		padding: 20rpx;
		font-size: 26rpx;
		color: #666;
		background: #F7F8FA;
		font-family: monospace;
		border-top: 1rpx solid #eee;
	}

	/* 底部输入栏 */
	.footer {
		background-color: rgba(255, 255, 255, 0.95);
		backdrop-filter: blur(10px);
		padding: 20rpx 30rpx;
		padding-bottom: calc(20rpx + env(safe-area-inset-bottom));
		border-top: 1rpx solid rgba(0, 0, 0, 0.05);
	}

	.feature-toggles {
		display: flex;
		gap: 20rpx;
		margin-bottom: 20rpx;
	}

	.toggle-chip {
		padding: 8rpx 24rpx;
		background: #F2F3F5;
		border-radius: 30rpx;
		font-size: 24rpx;
		color: #4E5969;
		display: flex;
		align-items: center;
		gap: 6rpx;
		transition: all 0.2s;
		border: 1px solid transparent;

		&.active {
			background: rgba(43, 101, 217, 0.1);
			color: $primary-blue;
			border-color: rgba(43, 101, 217, 0.3);
			font-weight: 500;
		}
	}

	.input-container {
		display: flex;
		align-items: flex-end;
		background: #fff;
		border-radius: 40rpx;
		border: 2rpx solid #E5E6EB;
		padding: 12rpx 16rpx;
		box-shadow: 0 4rpx 12rpx rgba(0, 0, 0, 0.03);
	}

	.main-input {
		flex: 1;
		min-height: 50rpx;
		max-height: 140rpx;
		font-size: 30rpx;
		padding: 10rpx;
		color: #1D2129;
	}

	.send-btn {
		width: 64rpx;
		height: 64rpx;
		background: #E5E6EB;
		border-radius: 50%;
		display: flex;
		align-items: center;
		justify-content: center;
		margin-left: 16rpx;
		flex-shrink: 0;
		transition: all 0.3s;
		color: #fff;
		font-weight: bold;

		&.active {
			background: $primary-blue;
			box-shadow: 0 4rpx 10rpx rgba(43, 101, 217, 0.3);
		}
	}

	/* 侧边栏 Drawer 样式 */
	.mask {
		position: fixed;
		top: 0;
		left: 0;
		right: 0;
		bottom: 0;
		background-color: rgba(0, 0, 0, 0.5);
		z-index: 998;
	}

	.drawer {
		position: fixed;
		top: 0;
		left: -80%;
		width: 80%;
		max-width: 600rpx;
		height: 100%;
		background-color: #fff;
		z-index: 999;
		transition: left 0.3s ease;
		display: flex;
		flex-direction: column;
		box-shadow: 4rpx 0 10rpx rgba(0, 0, 0, 0.1);

		&.show {
			left: 0;
		}
	}

	.drawer-header {
		padding: 40rpx 30rpx;
		border-bottom: 1rpx solid #eee;
		display: flex;
		justify-content: space-between;
		align-items: center;
		background-color: #f8f9fb;
	}

	.d-title {
		font-weight: bold;
		font-size: 34rpx;
	}

	.close-btn {
		font-size: 40rpx;
		color: #999;
		padding: 10rpx;
	}

	.history-list {
		flex: 1;
		height: 0;
		padding: 20rpx;
	}

	.history-item {
		padding: 24rpx;
		background: #f5f5f5;
		border-radius: 16rpx;
		margin-bottom: 20rpx;
		display: flex;
		flex-direction: column;
		gap: 8rpx;
		border: 2rpx solid transparent;

		&.active {
			background: #e6f4ff;
			border-color: #0066ff;
		}
	}

	.h-title {
		font-size: 28rpx;
		color: #333;
		white-space: nowrap;
		overflow: hidden;
		text-overflow: ellipsis;
	}

	.h-time {
		font-size: 22rpx;
		color: #999;
	}

	.delete-btn {
		align-self: flex-end;
		font-size: 24rpx;
		padding: 4rpx 10rpx;
		color: #ff4d4f;
	}

	.drawer-footer {
		padding: 30rpx;
		border-top: 1rpx solid #eee;
	}

	.new-chat-btn {
		background-color: #0066ff;
		color: #fff;
		border-radius: 40rpx;
		font-size: 30rpx;
	}

	/* Markdown 样式深度选择器 (::v-deep 用于穿透 scoped 样式) */
	::v-deep .markdown-body {
		font-size: 30rpx;
		line-height: 1.7;
		color: #1D2129;

		p {
			margin-bottom: 16rpx;
		}

		h3 {
			font-size: 32rpx;
			margin-top: 30rpx;
			margin-bottom: 16rpx;
			font-weight: bold;
		}

		ul,
		ol {
			padding-left: 36rpx;
			margin-bottom: 20rpx;
		}

		li {
			margin-bottom: 8rpx;
		}

		pre {
			background: #282c34;
			color: #abb2bf;
			padding: 24rpx;
			border-radius: 12rpx;
			margin: 20rpx 0;
			overflow-x: auto;
		}

		code {
			background-color: rgba(255, 80, 80, 0.1);
			color: #c0392b;
			padding: 4rpx 8rpx;
			border-radius: 6rpx;
			margin: 0 4rpx;
			font-family: monospace;
		}

		strong {
			font-weight: 600;
			color: #000;
		}
	}

	/* 光标闪烁动画 */
	.cursor {
		display: inline-block;
		width: 4rpx;
		height: 30rpx;
		background: #333;
		animation: blink 1s infinite;
		margin-left: 6rpx;
		vertical-align: middle;
	}

	@keyframes blink {

		0%,
		100% {
			opacity: 1;
		}

		50% {
			opacity: 0;
		}
	}
</style>