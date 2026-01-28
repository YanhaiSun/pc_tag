import tkinter as tk
from tkinter import filedialog, messagebox
import os
import sys
import pandas as pd
import qrcode
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import io

class QRLabelGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("二维码标签生成器")
        self.root.geometry("500x300")
        
        # 设置字体
        if sys.platform == 'darwin':  # macOS
            self.root.option_add('*Font', 'Helvetica 12')
        else:
            self.root.option_add('*Font', 'Arial 12')
        
        # 变量
        self.input_file = tk.StringVar()
        self.output_dir = tk.StringVar()
        self.output_dir.set(os.getcwd())
        
        # 创建界面
        self.create_widgets()
    
    def create_widgets(self):
        # 输入文件选择
        frame1 = tk.Frame(self.root, pady=10)
        frame1.pack(fill=tk.X, padx=20)
        
        tk.Label(frame1, text="数据文件:").pack(side=tk.LEFT, padx=10)
        tk.Entry(frame1, textvariable=self.input_file, width=40).pack(side=tk.LEFT, padx=10)
        tk.Button(frame1, text="浏览", command=self.browse_input).pack(side=tk.LEFT)
        
        # 输出路径选择
        frame2 = tk.Frame(self.root, pady=10)
        frame2.pack(fill=tk.X, padx=20)
        
        tk.Label(frame2, text="输出路径:").pack(side=tk.LEFT, padx=10)
        tk.Entry(frame2, textvariable=self.output_dir, width=40).pack(side=tk.LEFT, padx=10)
        tk.Button(frame2, text="浏览", command=self.browse_output).pack(side=tk.LEFT)
        
        # 生成按钮
        frame3 = tk.Frame(self.root, pady=20)
        frame3.pack(fill=tk.X, padx=20)
        
        self.generate_btn = tk.Button(frame3, text="生成二维码标签", command=self.generate, width=20, height=2)
        self.generate_btn.pack()
        
        # 状态信息
        self.status_var = tk.StringVar()
        self.status_var.set("准备就绪")
        frame4 = tk.Frame(self.root, pady=10)
        frame4.pack(fill=tk.X, padx=20)
        
        tk.Label(frame4, textvariable=self.status_var, fg="blue").pack()
    
    def browse_input(self):
        file_path = filedialog.askopenfilename(
            title="选择数据文件",
            filetypes=[("Excel文件", "*.xlsx"), ("所有文件", "*.*")]
        )
        if file_path:
            self.input_file.set(file_path)
    
    def browse_output(self):
        dir_path = filedialog.askdirectory(
            title="选择输出路径"
        )
        if dir_path:
            self.output_dir.set(dir_path)
    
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
        
        # 添加二维码到PDF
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
    
    def generate(self):
        input_file = self.input_file.get()
        output_dir = self.output_dir.get()
        
        # 验证输入
        if not input_file:
            messagebox.showerror("错误", "请选择数据文件")
            return
        
        if not os.path.exists(input_file):
            messagebox.showerror("错误", "数据文件不存在")
            return
        
        if not output_dir:
            messagebox.showerror("错误", "请选择输出路径")
            return
        
        if not os.path.exists(output_dir):
            messagebox.showerror("错误", "输出路径不存在")
            return
        
        # 输出文件路径
        output_file = os.path.join(output_dir, "qr_labels.pdf")
        
        # 检查文件是否存在
        if os.path.exists(output_file):
            if not messagebox.askyesno("文件存在", "输出文件已存在，是否覆盖？"):
                return
        
        try:
            self.status_var.set("正在读取数据...")
            self.root.update()
            
            # 读取数据文件
            df = pd.read_csv(input_file, sep='\t')
            
            self.status_var.set("正在生成PDF...")
            self.root.update()
            
            # 创建PDF文件
            c = canvas.Canvas(output_file, pagesize=A4)
            
            # 注册字体
            try:
                # 尝试使用当前目录下的PingFang.ttc字体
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
            
            # 计算每页可容纳的标签数量
            page_width, page_height = A4
            labels_per_row = int((page_width - 2*margin_x) / label_width)
            labels_per_column = int((page_height - 2*margin_y) / label_height)
            
            # 基础URL
            base_url = 'https://www.jiandaoyun.com/dashboard/app/6912cdd2a1396f1d50a5e8f2/form/6912cee796ea9c29dcdd0f9b/data/{data_id}/qr_link'
            
            # 遍历数据生成标签
            total_records = len(df)
            for i, (index, row) in enumerate(df.iterrows()):
                # 更新状态
                self.status_var.set(f"正在生成标签 {i+1}/{total_records}")
                self.root.update()
                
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
                self.generate_qr_label(c, x, y, qr_url, brand, category, serial, source, i)
            
            # 保存PDF文件
            c.save()
            
            self.status_var.set("生成完成！")
            messagebox.showinfo("成功", f"二维码标签已生成到:\n{output_file}")
            
        except Exception as e:
            self.status_var.set("生成失败")
            messagebox.showerror("错误", f"生成过程中出现错误:\n{str(e)}")

def main():
    root = tk.Tk()
    app = QRLabelGenerator(root)
    root.mainloop()

if __name__ == '__main__':
    main()
