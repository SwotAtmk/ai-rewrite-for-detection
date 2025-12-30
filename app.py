import os

import gradio as gr
import asyncio
from loguru import logger
from difflib import Differ
import jieba

from LLmGenerateFunction.generate_function import LLmAsyncGeneration
from tools import is_chinese, check_api
import pysbd
root_dir = os.path.dirname(os.path.abspath(__file__))


def diff_texts(text1, text2):
    tokens1 = list(jieba.cut(text1))
    tokens2 = list(jieba.cut(text2))

    d = Differ()
    diff = d.compare(tokens1, tokens2)

    result = [
        (token[2:], token[0] if token[0] in ('+', '-') else None)
        for token in diff
    ]
    return result


def rewrite_and_validate(rewrite_text):
    if len(rewrite_text) > 2000:
        return "错误：输入文本超过2000字限制，请缩短后重试。", []

    if is_chinese(rewrite_text):
        seg = pysbd.Segmenter(language="zh", clean=False)
    else:
        seg = pysbd.Segmenter(language="en", clean=False)

    paragraphs = rewrite_text.split('\n')
    rewritten_paragraphs = []

    for paragraph in paragraphs:
        if not paragraph.strip():
            rewritten_paragraphs.append(paragraph)
            continue

        sentences = seg.segment(paragraph)
        rewritten_sentences = []

        for sentence in sentences:
            if not sentence.strip():
                rewritten_sentences.append(sentence)
                continue

            if is_chinese(sentence):
                current_model_list = ["tx_matrix_rewrite_zh"]
            else:
                current_model_list = ["tx_matrix_rewrite_en"]

            text_list = []
            max_retries = 3

            for retry in range(max_retries):
                try:
                    res = []
                    for llm_model_type in current_model_list:
                        r = asyncio.run(LLmAsyncGeneration(sentence, llm_model_type,additional_type='model'))
                        res.append(r)
                    for i in res:
                        if isinstance(i['model_content'], dict):
                            text_list.append(i['model_content']['result_content'])
                        else:
                            text_list.append(i['model_content'])

                    if text_list:
                        break
                except Exception as e:
                    if retry == max_retries - 1:
                        logger.error(f"改写失败，已重试{max_retries}次: {e}")
                    continue

            if not text_list:
                rewritten_sentences.append(sentence)
                continue

            best_result = None
            best_human_prob = -1
            for j, text in enumerate(text_list):
                try:
                    if not text:
                        continue
                    if is_chinese(text):
                        check_model = "zhuque_model"
                    else:
                        check_model = "weipu_en_model"
                    rdata = check_api(text,check_model)
                    if 'results' in rdata and len(rdata['results']) > 0:
                        result_item = rdata['results'][0]
                        human_prob = result_item.get('human_prob', 0)

                        if human_prob > best_human_prob:
                            best_human_prob = human_prob
                            best_result = text_list[j]
                except Exception as e:
                    pass

            if best_result:
                rewritten_sentences.append(best_result)
            else:
                rewritten_sentences.append(text_list[0])

        rewritten_paragraph = ''.join(rewritten_sentences)
        rewritten_paragraphs.append(rewritten_paragraph)

    final_result = '\n'.join(rewritten_paragraphs)
    diff_result = diff_texts(rewrite_text, final_result)
    return final_result, diff_result


baidu_tj = '''<script> 
    var _hmt = _hmt || []; 
    (function() { 
      var hm = document.createElement("script"); 
      hm.src = "https://hm.baidu.com/hm.js?bc6854620f41af7223d3cafb7c09f903"; 
      var s = document.getElementsByTagName("script")[0]; 
      s.parentNode.insertBefore(hm, s); 
    })(); 
</script>
'''

with gr.Blocks(title="零AI味过腾讯朱雀检测 · 拟人化AI改写助手", theme=gr.themes.Soft(primary_hue="violet", secondary_hue="indigo"),
               head=baidu_tj) as demo:
    gr.HTML(r"""
    <div style="text-align: center; margin-bottom: 20px; padding-top: 20px;">
        <style>
            .theme-title {
                line-height: 66px;
                font-size: 36px;
                font-weight: bold;
                margin: 0;
                display: inline-block;
                color: #ffffff;
            }
        </style>
        <script>
            (function() {
                function updateTitleColor() {
                    const titleElement = document.querySelector('.theme-title');
                    if (!titleElement) return;
                    
                    const body = document.body;
                    const computedStyle = window.getComputedStyle(body);
                    const backgroundColor = computedStyle.backgroundColor;
                    
                    const rgb = backgroundColor.match(/\d+/g);
                    if (rgb) {
                        const r = parseInt(rgb[0]);
                        const g = parseInt(rgb[1]);
                        const b = parseInt(rgb[2]);
                        const brightness = (r * 299 + g * 587 + b * 114) / 1000;
                        
                        if (brightness >= 128) {
                            titleElement.style.color = '#000000';
                        } else {
                            titleElement.style.color = '#ffffff';
                        }
                    }
                }
                
                if (document.readyState === 'loading') {
                    document.addEventListener('DOMContentLoaded', updateTitleColor);
                } else {
                    updateTitleColor();
                }
                
                window.addEventListener('load', updateTitleColor);
                setTimeout(updateTitleColor, 100);
            })();
        </script>
        <h1 class="theme-title">
            零AI味过腾讯朱雀检测 · 拟人化AI改写助手
        </h1>
        <div style="color: #a7a7a7;line-height:50px;font-size: 16px; font-weight: bold; margin-bottom: 20px; text-align: center;">✨ 网文/公众号/小红书等防限流，流量激增无上限</div>
    </div>
    """)

    with gr.Row():
        with gr.Column():
            input_text = gr.Textbox(label="仅支持中英文文本改写", lines=10, placeholder="请输入需要改写的文本...",
                                    max_length=2000, elem_id="input_text")
            submit_btn = gr.Button("开始改写", variant="primary", elem_id="submit")
            gr.Markdown("### 使用说明")
            gr.Markdown("""
            - 支持中英文文本改写
            - 能够高度保留原有内容，只消除AI特征痕迹
            - 实时适配最新朱雀AI检测模型快速降低AI率
            - 自动按段落保留原有结构
            - 一键复制改写结果
            - 改写结果差异内容高亮显示
            - 多次反复改写效果更佳
            - 文本内容越长效果越好
            """)
        with gr.Column():
            output_text = gr.Textbox(label="改写结果", lines=10, show_copy_button=True)
            diff_text = gr.HighlightedText(label="改写前后比对", color_map={"+": "#a7f3d0", "-": "#fecaca"},
                                           show_legend=True, elem_id="diff_text")
            gr.HTML("""
            <style>
                #diff_text {
                    max-height: 250px;
                    overflow-y: auto;
                }
            </style>
            <div style="padding: 20px; background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); border-radius: 12px; border: 1px solid #0f3460; text-align: center; height: 100%; box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);">
                <div style="font-size: 18px; font-weight: bold; color: #667eea; margin-bottom: 12px;">🔬 验证改写效果</div>
                <div style="font-size: 13px; color: #e0e0e0; margin-bottom: 15px; line-height: 1.5;">
                    使用腾讯朱雀AI检测工具验证改写后的文本，确保通过AI检测
                </div>
                <a href="https://matrix.tencent.com/ai-detect/" target="_blank" style="display: inline-block; padding: 12px 30px; background: linear-gradient(90deg, #667eea, #764ba2); color: white; text-decoration: none; border-radius: 20px; font-size: 16px; font-weight: bold; transition: all 0.3s ease; box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);">
                    🔗 免费检测 - 腾讯朱雀AI检测助手
                </a>
                <div style="margin-top: 10px; font-size: 12px; color: #a0a0a0;">点击上方链接，免费使用腾讯朱雀AI检测工具验证改写效果</div>
            </div>
            """)

    submit_btn.click(
        fn=rewrite_and_validate,
        inputs=input_text,
        outputs=[output_text, diff_text],
        concurrency_limit=1
    )

    gr.Markdown("---")
    gr.Markdown("## 🎯 改写效果实例")
    gr.Image(value="effect_comparison.jpg", label="改写前后效果对比示例", show_download_button=False, container=True, height=400, width=800, elem_id="effect_image")
    gr.Markdown("---")
    gr.Markdown("""## 开发者信息

由[淘项有术](https://admins.taoxiangyoushu.com/#/reg_jh?code=ddfqHaN)提供技术支持

淘项有术是一个专注于风口好项目的创业与兼职平台，致力于帮助代理商和供应商实现价值共赢。平台汇聚了多种优质项目，为用户提供从项目选择到推广运营的全流程支持。无论你是想创业的大学生、寻找副业的宝妈，还是需要拓展客源的供应商，都能在淘项有术找到适合自己的风口项目，轻松淘出第一桶金。

📌 **了解更多优质项目，请访问：** [淘项有术](https://admins.taoxiangyoushu.com/#/reg_jh?code=ddfqHaN)

🔗 **立即注册开启创业之旅：** [https://admins.taoxiangyoushu.com](https://admins.taoxiangyoushu.com/#/reg_jh?code=ddfqHaN)

🎁 **平台福利：**
- 💰 **免费试用**：注册即可免费体验丰富的AI工具功能
- 🔑 **API_KEY申请**：联系客服申请API密钥
- 📚 **技术支持**：专业技术团队提供技术支持
- 🚀 **持续更新**：定期更新系统功能和平台项目，保持技术领先丰富项目
- 💎 **丰富项目**：平台提供多种有趣的项目，轻松上手

🎁 **平台优势：**
- 🤝 **双端服务**：代理商推广获利，供应商拓展客源
- 📚 **专业培训**：提供运营课程培训，教你如何推广快速上手
- 🔑 **低门槛入驻**：注册即可开始，无需经验
""")

demo.launch(
    # server_port=7860,
    # server_name="0.0.0.0",
    favicon_path=os.path.join(root_dir, "logo.ico"),
)