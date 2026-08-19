from toolbox import CatchException
from crazy_functions.crazy_utils import prepare_file_manifest, summarize_papers


def 解析Paper(file_manifest, project_folder, top_p, temperature, chatbot, history, systemPromptTxt):
    yield from summarize_papers(file_manifest, project_folder, top_p, temperature, chatbot, history)


@CatchException
def 读文章写摘要(txt, top_p, temperature, chatbot, history, systemPromptTxt, WEB_PORT):
    history = []    # 清空历史，以免输入溢出
    project_folder, file_manifest = yield from prepare_file_manifest(
        txt, chatbot, history, extensions=['tex'], file_type_desc='.tex')
    if file_manifest is None: return
    yield from 解析Paper(file_manifest, project_folder, top_p, temperature, chatbot, history, systemPromptTxt)
