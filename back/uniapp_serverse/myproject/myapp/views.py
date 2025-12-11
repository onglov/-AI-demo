# myapp/views.py

import json
from django.http import StreamingHttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from openai import OpenAI

# ==============================================================================
# 配置区域
# ==============================================================================
DASHSCOPE_API_KEY = "sk-8ca44078d9754a3fabf5e6e75823a310"
# ==============================================================================
# 核心业务逻辑层
# ==============================================================================

def generate_stream_generator(data):
    """
    流式生成器函数

    功能：
    1. 负责与大模型 API 进行交互。
    2. 将流式返回的数据块（Chunk）实时清洗并封装成前端可解析的 JSON 格式。
    3. 使用 Python 的 yield 关键字逐行输出，保持 HTTP 连接不中断。

    参数:
    data (dict): 从 View 层传递过来的请求数据字典。
    """

    # 初始化 OpenAI 客户端
    # 这里使用的是阿里云 DashScope 的兼容接口
    client = OpenAI(
        api_key=DASHSCOPE_API_KEY,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )

    # --- 1. 参数提取与校验 ---
    # 使用 .get() 防止因字段缺失导致的 KeyError
    message = data.get('message', '')  # 当前用户输入的问题
    history = data.get('history', [])  # 历史对话上下文（用于保持对话连续性）
    enable_thinking = data.get('enable_thinking', False)  # 是否开启"深度思考"模式
    enable_search = data.get('enable_search', False)  # 是否开启"联网搜索"模式

    # --- 2. 构建请求上下文 ---
    # 将历史记录与当前新问题拼接，形成完整的对话链
    messages = history + [{'role': 'user', 'content': message}]

    # --- 3. 配置模型特定参数 ---
    # extra_body 用于传递 OpenAI 标准接口之外的特定厂商参数
    extra_body = {}
    if enable_thinking:
        extra_body["enable_thinking"] = True  # 启用思维链（CoT）
    if enable_search:
        extra_body["enable_search"] = True  # 启用联网增强

    try:
        # --- 4. 发起 API 请求 ---
        # stream=True 是关键，它告诉服务器不要等待生成结束，而是通过 SSE 协议分块返回
        completion = client.chat.completions.create(
            model="qwen-plus",  # 模型名称，可根据需求更换为 qwen-max 等
            messages=messages,
            stream=True,  # 开启流式模式
            extra_body=extra_body,
            stream_options={"include_usage": True}  # 请求返回 Token 使用量统计
        )

        # --- 5. 逐块处理流式响应 ---
        for chunk in completion:
            # 如果当前的 chunk 为空或没有选择项，跳过
            if not chunk.choices: continue

            delta = chunk.choices[0].delta

            # 场景 A: 处理模型的"深度思考/推理"内容 (Reasoning Content)
            # 这通常发生在模型正式回答之前的思考阶段
            if hasattr(delta, "reasoning_content") and delta.reasoning_content:
                # 封装为 JSON 字符串，ensure_ascii=False 确保中文不被转义
                data_json = json.dumps({
                    "type": "reasoning",  # 标记类型为思考过程
                    "content": delta.reasoning_content
                }, ensure_ascii=False)
                # yield 将数据推送到 HTTP 流中，"\n" 是分包符，前端据此分割数据
                yield data_json + "\n"

            # 场景 B: 处理模型的"正式回答"内容 (Answer Content)
            # 这是模型思考结束后的最终输出
            if hasattr(delta, "content") and delta.content:
                data_json = json.dumps({
                    "type": "answer",  # 标记类型为正式回答
                    "content": delta.content
                }, ensure_ascii=False)
                yield data_json + "\n"

    except Exception as e:
        # --- 6. 异常处理 ---
        # 如果 API 调用过程中发生错误（如网络中断、Key失效），
        # 将错误信息封装为 JSON 返回给前端，防止前端连接挂起。
        yield json.dumps({
            "type": "error",
            "content": str(e)
        }, ensure_ascii=False) + "\n"


# ==============================================================================
# 视图层 (View Layer)
# ==============================================================================

@csrf_exempt
# @csrf_exempt 装饰器说明：
# Django 默认开启 CSRF 防护，要求 POST 请求携带 CSRF Token。
# 对于这种对外公开的 API 接口（通常由 App 或第三方调用），我们需要关闭此检查，
# 否则前端请求会被 403 Forbidden 拦截。
def chat_endpoint(request):
    """
    Chat API 入口端点
    URL 映射: /api/chat
    """

    # 仅允许 POST 请求
    if request.method == "POST":
        try:
            # --- 1. 请求体解析 ---
            # Django 不像 FastAPI 那样自动处理 Pydantic 模型，
            # 因此我们需要手动从 request.body 中读取原始字节流并解析为 JSON 字典。
            data = json.loads(request.body)

            # --- 2. 返回流式响应 ---
            # StreamingHttpResponse 是 Django 处理流式传输的核心类。
            # 它接受一个迭代器（这里是 generate_stream_generator 函数），
            # 并将迭代器产生的数据实时通过 HTTP 连接发送给客户端，而不是等待全部生成完毕。
            return StreamingHttpResponse(
                generate_stream_generator(data),
                content_type="text/plain"  # 也可以使用 text/event-stream，但 text/plain 兼容性更好
            )

        except json.JSONDecodeError:
            # 如果请求体不是合法的 JSON 格式，返回 400 错误
            return JsonResponse({"error": "Invalid JSON data"}, status=400)
    else:
        # 如果使用了 GET 等其他方法，返回 405 方法不允许
        return JsonResponse({"error": "Method not allowed, use POST"}, status=405)