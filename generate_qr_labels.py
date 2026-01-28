import pandas as pd
import qrcode
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph
from reportlab.lib.enums import TA_LEFT
import io

def generate_qr_label(c, x, y, qr_data, brand, category, serial, source, index):
    # 生成二维码
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=1,
        border=1,
    )
    qr.add_data(qr_data)
    qr.make(fit=True)
    
    # 将二维码转换为图像
    img = qr.make_image(fill_color="black", back_color="white")
    
    # 保存二维码到临时文件
    temp_file = f'qr_temp_{index}.png'
    img.save(temp_file)
    
    # 在左侧添加二维码
    c.drawImage(temp_file, x, y, width=20*mm, height=20*mm)
    
    # 删除临时文件
    import os
    os.remove(temp_file)
    
    # 在右侧添加文本
    try:
        # 尝试使用PingFang字体
        c.setFont("PingFang", 8)
    except:
        try:
            # 如果失败，尝试使用STHeiti字体
            c.setFont("STHeiti", 8)
        except:
            try:
                # 如果失败，尝试使用Hiragino字体
                c.setFont("Hiragino", 8)
            except:
                # 如果都失败，使用默认字体
                c.setFont("Helvetica", 8)
    c.drawString(x + 24*mm, y + 16*mm, f'品牌：{brand}')
    c.drawString(x + 24*mm, y + 12*mm, f'类别：{category}')
    c.drawString(x + 24*mm, y + 8*mm, f'序列号：{serial}')
    c.drawString(x + 24*mm, y + 4*mm, f'来源：{source}')

def main():
    # 读取TSV文件
    df = pd.read_csv('data.xlsx', sep='\t')
    
    # 创建PDF文件
    c = canvas.Canvas('qr_labels.pdf', pagesize=A4)
    
    # 注册PingFang字体
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    try:
        # 尝试使用当前目录下的PingFang.ttc字体
        pdfmetrics.registerFont(TTFont('PingFang', 'PingFang.ttc'))
    except Exception as e:
        print(f"无法加载PingFang.ttc字体: {e}")
        # 如果失败，尝试使用系统中文字体
        try:
            pdfmetrics.registerFont(TTFont('STHeiti', '/System/Library/Fonts/STHeiti Medium.ttc'))
        except:
            try:
                pdfmetrics.registerFont(TTFont('Hiragino', '/System/Library/Fonts/Hiragino Sans GB.ttc'))
            except:
                # 如果都失败，使用默认字体
                c.setFont("Helvetica", 8)
    
    # 标签尺寸
    label_width = 73*mm
    label_height = 25*mm
    
    # 页面边距
    margin_x = 10*mm
    margin_y = 10*mm
    
    # 计算每页可容纳的标签数量
    page_width, page_height = A4
    labels_per_row = int((page_width - 2*margin_x) / label_width)
    labels_per_column = int((page_height - 2*margin_y) / label_height)
    
    # 基础URL
    base_url = 'https://www.jiandaoyun.com/dashboard/app/6912cdd2a1396f1d50a5e8f2/form/6912cee796ea9c29dcdd0f9b/data/{data_id}/qr_link'
    
    # 遍历数据生成标签
    for i, (index, row) in enumerate(df.iterrows()):
        # 计算标签位置
        row_idx = i // labels_per_row
        col_idx = i % labels_per_row
        
        # 检查是否需要新页面
        if row_idx >= labels_per_column:
            c.showPage()
            row_idx = 0
            col_idx = 0
        
        # 计算坐标
        x = margin_x + col_idx * label_width
        y = page_height - margin_y - (row_idx + 1) * label_height
        
        # 获取数据
        data_id = row['data_id']
        brand = row['品牌']
        category = row['类别']
        serial = row['序列号']
        source = row['来源']
        
        # 生成完整URL
        qr_url = base_url.format(data_id=data_id)
        
        # 生成标签
        generate_qr_label(c, x, y, qr_url, brand, category, serial, source, i)
    
    # 保存PDF文件
    c.save()
    print('二维码标签已生成：qr_labels.pdf')

if __name__ == '__main__':
    main()
