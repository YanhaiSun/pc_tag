import os
import sys
import pandas as pd
import qrcode
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import argparse

class QRLabelGenerator:
    def __init__(self):
        pass
    
    def generate_qr_label(self, c, x, y, qr_data, brand, category, serial, source, index):
        # 生成二维码
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=1,
            border=1,
        )
        qr.add_data(qr_data)
        qr.make(fit=True)
        
        # 保存二维码到临时文件
        temp_file = f'qr_temp_{index}.png'
        img = qr.make_image(fill_color="black", back_color="white")
        img.save(temp_file)
        
        # 页面尺寸
        page_width = 73*mm
        page_height = 25*mm
        
        # 二维码尺寸（缩小）
        qr_width = 16*mm
        qr_height = 16*mm
        
        # 计算二维码位置（左侧垂直居中）
        qr_x = 2*mm
        qr_y = (page_height - qr_height) / 2
        
        # 添加二维码到PDF
        c.drawImage(temp_file, qr_x, qr_y, width=qr_width, height=qr_height)
        
        # 删除临时文件
        os.remove(temp_file)
        
        # 文本区域位置（右侧）
        text_x = qr_x + qr_width + 4*mm
        line_spacing = 6  # 增加行间距到6mm
        total_text_height = line_spacing * 3  # 3个间距，4行文本
        text_y = (page_height - total_text_height) / 2
        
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
        c.drawString(text_x, text_y + line_spacing * 3, f'品牌：{brand}')
        c.drawString(text_x, text_y + line_spacing * 2, f'类别：{category}')
        c.drawString(text_x, text_y + line_spacing * 1, f'序列号：{serial}')
        c.drawString(text_x, text_y, f'来源：{source}')
    
    def generate(self, input_file, output_dir):
        print("正在读取数据...")
        
        # 读取数据文件
        df = pd.read_csv(input_file, sep='\t')
        
        # 输出文件路径
        output_file = os.path.join(output_dir, "qr_labels.pdf")
        
        # 检查文件是否存在
        if os.path.exists(output_file):
            while True:
                answer = input("输出文件已存在，是否覆盖？(y/n): ")
                if answer.lower() == 'y':
                    break
                elif answer.lower() == 'n':
                    print("操作取消")
                    return
                else:
                    print("请输入 y 或 n")
        
        print("正在生成PDF...")
        
        # 创建PDF文件，页面大小设置为标签尺寸
        from reportlab.lib.pagesizes import landscape
        label_pagesize = (73*mm, 25*mm)
        c = canvas.Canvas(output_file, pagesize=label_pagesize)
        
        # 注册字体
        try:
            # 检查是否在PyInstaller打包环境中
            if hasattr(sys, '_MEIPASS'):
                # 在打包环境中，字体文件在临时目录中
                font_path = os.path.join(sys._MEIPASS, 'PingFang.ttc')
                if os.path.exists(font_path):
                    pdfmetrics.registerFont(TTFont('PingFang', font_path))
            else:
                # 在非打包环境中，字体文件在当前目录
                if os.path.exists('PingFang.ttc'):
                    pdfmetrics.registerFont(TTFont('PingFang', 'PingFang.ttc'))
                elif os.path.exists('pingfang.ttf'):
                    pdfmetrics.registerFont(TTFont('PingFang', 'pingfang.ttf'))
        except Exception as e:
            print(f"无法加载PingFang字体: {e}")
            # 尝试使用系统中文字体
            try:
                if sys.platform == 'darwin':  # macOS
                    pdfmetrics.registerFont(TTFont('STHeiti', '/System/Library/Fonts/STHeiti Medium.ttc'))
                elif sys.platform == 'win32':  # Windows
                    # Windows系统字体路径
                    pass
            except:
                pass
        
        # 标签尺寸
        label_width = 73*mm
        label_height = 25*mm
        
        # 页面边距
        margin_x = 10*mm
        margin_y = 10*mm
        
        # 基础URL
        base_url = 'https://www.jiandaoyun.com/dashboard/app/6912cdd2a1396f1d50a5e8f2/form/6912cee796ea9c29dcdd0f9b/data/{data_id}/qr_link'
        
        # 遍历数据生成标签
        total_records = len(df)
        for i, (index, row) in enumerate(df.iterrows()):
            # 更新状态
            print(f"正在生成标签 {i+1}/{total_records}")
            
            # 每页只放一个标签，页面大小与标签大小相同
            page_width, page_height = label_pagesize
            x = 0
            y = 0
            
            # 获取数据
            data_id = row['data_id']
            brand = row['品牌']
            category = row['类别']
            serial = row['序列号']
            source = row['来源']
            
            # 生成完整URL
            qr_url = base_url.format(data_id=data_id)
            
            # 生成标签
            self.generate_qr_label(c, x, y, qr_url, brand, category, serial, source, i)
            
            # 除了最后一个标签，其他标签后都添加新页面
            if i < total_records - 1:
                c.showPage()
        
        # 保存PDF文件
        c.save()
        
        print(f"生成完成！二维码标签已生成到: {output_file}")

def main():
    parser = argparse.ArgumentParser(description='二维码标签生成器')
    parser.add_argument('-i', '--input', help='数据文件路径')
    parser.add_argument('-o', '--output', help='输出路径')
    
    args = parser.parse_args()
    
    # 如果没有提供参数，使用交互式输入
    if not args.input:
        input_file = input("请输入数据文件路径: ")
    else:
        input_file = args.input
    
    if not args.output:
        output_dir = input("请输入输出路径 (默认: 当前目录): ")
        if not output_dir:
            output_dir = os.getcwd()
    else:
        output_dir = args.output
    
    # 验证输入
    if not input_file:
        print("错误: 请提供数据文件路径")
        return
    
    if not os.path.exists(input_file):
        print(f"错误: 数据文件不存在: {input_file}")
        return
    
    if not output_dir:
        print("错误: 请提供输出路径")
        return
    
    if not os.path.exists(output_dir):
        print(f"错误: 输出路径不存在: {output_dir}")
        return
    
    # 生成标签
    generator = QRLabelGenerator()
    generator.generate(input_file, output_dir)

if __name__ == '__main__':
    main()
