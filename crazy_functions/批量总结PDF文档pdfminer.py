from toolbox import CatchException
from crazy_functions.crazy_utils import (announce_plugin_info, check_dependencies, prepare_file_manifest,
                                        read_text_file, summarize_papers)


def readPdf(pdfPath):
    """
    读取pdf文件，返回文本内容
    """
    import pdfminer
    from pdfminer.pdfparser import PDFParser
    from pdfminer.pdfdocument import PDFDocument
    from pdfminer.pdfpage import PDFPage, PDFTextExtractionNotAllowed
    from pdfminer.pdfinterp import PDFResourceManager, PDFPageInterpreter
    from pdfminer.layout import LAParams
    from pdfminer.converter import PDFPageAggregator

    fp = open(pdfPath, 'rb')

    # Create a PDF parser object associated with the file object
    parser = PDFParser(fp)

    # Create a PDF document object that stores the document structure.
    # Password for initialization as 2nd parameter
    document = PDFDocument(parser)
    # Check if the document allows text extraction. If not, abort.
    if not document.is_extractable:
        raise PDFTextExtractionNotAllowed

    # Create a PDF resource manager object that stores shared resources.
    rsrcmgr = PDFResourceManager()

    # BEGIN LAYOUT ANALYSIS.
    # Set parameters for analysis.
    laparams = LAParams(
        char_margin=10.0,
        line_margin=0.2,
        boxes_flow=0.2,
        all_texts=False,
    )
    # Create a PDF page aggregator object.
    device = PDFPageAggregator(rsrcmgr, laparams=laparams)
    # Create a PDF interpreter object.
    interpreter = PDFPageInterpreter(rsrcmgr, device)

    # loop over all pages in the document
    outTextList = []
    for page in PDFPage.create_pages(document):
        # read the page into a layout object
        interpreter.process_page(page)
        layout = device.get_result()
        for obj in layout._objs:
            if isinstance(obj, pdfminer.layout.LTTextBoxHorizontal):
                outTextList.append(obj.get_text())

    return outTextList


def read_tex_or_pdf(file_path):
    """
        读取.tex文件或用pdfminer读取.pdf文件。
    """
    if ".pdf" in file_path.lower():
        from bs4 import BeautifulSoup
        file_content = readPdf(file_path)
        return BeautifulSoup(''.join(file_content), features="lxml").body.text.encode('gbk', 'ignore').decode('gbk')
    return read_text_file(file_path)


def 解析Paper(file_manifest, project_folder, top_p, temperature, chatbot, history, systemPromptTxt):
    yield from summarize_papers(file_manifest, project_folder, top_p, temperature, chatbot, history,
                                read_file_content=read_tex_or_pdf)


@CatchException
def 批量总结PDF文档pdfminer(txt, top_p, temperature, chatbot, history, systemPromptTxt, WEB_PORT):
    history = []    # 清空历史，以免输入溢出

    # 基本信息：功能、贡献者
    yield from announce_plugin_info(chatbot, history,
        "批量总结PDF文档，此版本使用pdfminer插件，带token约简功能。函数插件贡献者: Euclid-Jie。")

    # 尝试导入依赖，如果缺少依赖，则给出安装建议
    if not (yield from check_dependencies(chatbot, history, txt, ['pdfminer', 'bs4'],
                                          'pdfminer beautifulsoup4')): return

    # 检测输入参数，搜索需要处理的文件清单
    project_folder, file_manifest = yield from prepare_file_manifest(
        txt, chatbot, history, extensions=['tex', 'pdf'], file_type_desc='.tex或pdf')
    if file_manifest is None: return

    yield from 解析Paper(file_manifest, project_folder, top_p, temperature, chatbot, history, systemPromptTxt)
