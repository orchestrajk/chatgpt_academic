import os

from toolbox import CatchException
from crazy_functions.crazy_utils import (announce_plugin_info, check_dependencies, prepare_file_manifest,
                                        summarize_file_manifest)


def read_word_document(file_path):
    """
        读取word文档的文本内容。
        docx格式跨平台（pip install python-docx），doc格式仅支持Win平台（pip install pywin32）。
    """
    if file_path.split(".")[-1] == "docx":
        from docx import Document
        doc = Document(file_path)
        return "\n".join([para.text for para in doc.paragraphs])

    import win32com.client
    word = win32com.client.Dispatch("Word.Application")
    word.visible = False
    # 打开文件
    word.Documents.Open(os.getcwd() + '/' + file_path)
    doc = word.ActiveDocument
    file_content = doc.Range().Text
    doc.Close()
    word.Quit()
    return file_content


def 解析docx(file_manifest, project_folder, top_p, temperature, chatbot, history, systemPromptTxt):
    # private_upload里面的文件名在解压zip后容易出现乱码（rar和7z格式正常），故可以只分析文章内容，不输入文件名
    yield from summarize_file_manifest(
        file_manifest, project_folder, top_p, temperature, chatbot, history,
        file_prompt='请对下面的文章片段用中英文做概述，文件名是{file_name},文章内容是 ```{file_content}```',
        show_prompt='[{index}/{total}] 假设你是论文审稿专家，请对下面的文章片段做概述: {file_path}',
        first_file_prefix="接下来请你逐文件分析下面的论文文件，",
        final_prompt='根据你上述的分析，对全文进行概括，用学术性语言写一段中文摘要，然后再写一篇英文的。',
        read_file_content=read_word_document,
        index_offset=1)


@CatchException
def 总结word文档(txt, top_p, temperature, chatbot, history, systemPromptTxt, WEB_PORT):
    # 基本信息：功能、贡献者
    yield from announce_plugin_info(chatbot, history, "批量总结Word文档。函数插件贡献者: JasonGuo1")

    # 尝试导入依赖，如果缺少依赖，则给出安装建议
    if not (yield from check_dependencies(chatbot, history, txt, ['docx'], 'python-docx pywin32')): return

    # 清空历史，以免输入溢出
    history = []

    # 检测输入参数，搜索需要处理的文件清单
    project_folder, file_manifest = yield from prepare_file_manifest(
        txt, chatbot, history, extensions=['docx', 'doc'], file_type_desc='.docx或doc')
    if file_manifest is None: return

    # 开始正式执行任务
    yield from 解析docx(file_manifest, project_folder, top_p, temperature, chatbot, history, systemPromptTxt)
