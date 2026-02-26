# -*- coding: utf-8 -*-
"""
批量照片转PDF桌面应用
Photo2PDF - 批量将图片转换为PDF文件
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import sys
import shutil
from PIL import Image
import img2pdf
import logging

# ==================== 配置 ====================
# 支持的图片格式
SUPPORTED_FORMATS = ['.jpg', '.jpeg', '.png', '.bmp']

# A4尺寸 (300DPI)
A4_WIDTH = 2100
A4_HEIGHT = 2970

# 颜色配置
COLOR_PRIMARY = '#3498db'        # 主色-蓝色
COLOR_SECONDARY = '#2c3e50'       # 次要色-深灰蓝
COLOR_BG = '#ecf0f1'              # 背景色-浅灰
COLOR_HOVER = '#2980b9'           # 悬停色
COLOR_DANGER = '#e74c3c'          # 危险色-红色
COLOR_SUCCESS = '#27ae60'         # 成功色-绿色

# ==================== 日志配置 ====================
def setup_logging():
    """配置日志记录"""
    log_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'error.log')
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        encoding='utf-8'
    )


# ==================== 主应用类 ====================
class Photo2PDFApp:
    """批量照片转PDF应用程序"""

    def __init__(self, root):
        self.root = root
        self.root.title("批量照片转PDF")
        self.root.geometry("900x700")
        self.root.minsize(900, 700)

        # 设置背景色
        self.root.configure(bg=COLOR_BG)

        # 图片文件列表（存储完整路径）
        self.image_files = []

        # 初始化日志
        setup_logging()

        # 创建界面
        self.create_widgets()

    def create_widgets(self):
        """创建所有界面组件"""
        # 设置样式
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TFrame', background=COLOR_BG)
        style.configure('TLabel', background=COLOR_BG, foreground=COLOR_SECONDARY, font=('Microsoft YaHei UI', 10))
        style.configure('TButton', font=('Microsoft YaHei UI', 10, 'bold'))

        # ===== 1. 文件选择区 =====
        frame_files = ttk.Frame(self.root)
        frame_files.pack(fill='x', padx=20, pady=(15, 10))

        self.btn_add = tk.Button(
            frame_files, text="添加图片",
            command=self.add_images,
            bg=COLOR_PRIMARY, fg='white',
            font=('Microsoft YaHei UI', 10, 'bold'),
            width=12, height=1,
            relief='flat', cursor='hand2'
        )
        self.btn_add.pack(side='left', padx=(0, 10))
        self.bind_hover(self.btn_add, COLOR_PRIMARY, COLOR_HOVER)

        self.btn_clear = tk.Button(
            frame_files, text="清空列表",
            command=self.clear_list,
            bg=COLOR_DANGER, fg='white',
            font=('Microsoft YaHei UI', 10, 'bold'),
            width=10, height=1,
            relief='flat', cursor='hand2'
        )
        self.btn_clear.pack(side='left')
        self.bind_hover(self.btn_clear, COLOR_DANGER, '#c0392b')

        # ===== 2. 预览列表区 =====
        frame_list = ttk.Frame(self.root)
        frame_list.pack(fill='both', expand=True, padx=20, pady=10)

        # 创建列表框和滚动条
        list_frame = tk.Frame(frame_list, bg=COLOR_BG)
        list_frame.pack(fill='both', expand=True)

        self.listbox = tk.Listbox(
            list_frame,
            selectmode='extended',
            font=('Consolas', 10),
            bg='white',
            fg=COLOR_SECONDARY,
            highlightthickness=1,
            highlightcolor=COLOR_PRIMARY,
            highlightbackground='#bdc3c7'
        )
        self.listbox.pack(side='left', fill='both', expand=True)

        scrollbar = tk.Scrollbar(list_frame, orient='vertical', command=self.listbox.yview)
        scrollbar.pack(side='right', fill='y')
        self.listbox.configure(yscrollcommand=scrollbar.set)

        # 绑定右键菜单
        self.listbox.bind('<Button-3>', self.show_context_menu)

        # 创建右键菜单
        self.context_menu = tk.Menu(self.listbox, tearoff=0)
        self.context_menu.add_command(label="删除", command=self.delete_selected)

        # ===== 3. 排序操作区 =====
        frame_sort = ttk.Frame(self.root)
        frame_sort.pack(fill='x', padx=20, pady=10)

        sort_frame = tk.Frame(frame_sort, bg=COLOR_BG)
        sort_frame.pack()

        self.btn_move_up = tk.Button(
            sort_frame, text="↑ 上移",
            command=self.move_up,
            bg=COLOR_SECONDARY, fg='white',
            font=('Microsoft YaHei UI', 10),
            width=8, height=1,
            relief='flat', cursor='hand2'
        )
        self.btn_move_up.pack(side='left', padx=5)
        self.bind_hover(self.btn_move_up, COLOR_SECONDARY, '#1a252f')

        self.btn_move_down = tk.Button(
            sort_frame, text="↓ 下移",
            command=self.move_down,
            bg=COLOR_SECONDARY, fg='white',
            font=('Microsoft YaHei UI', 10),
            width=8, height=1,
            relief='flat', cursor='hand2'
        )
        self.btn_move_down.pack(side='left', padx=5)
        self.bind_hover(self.btn_move_down, COLOR_SECONDARY, '#1a252f')

        self.btn_move_top = tk.Button(
            sort_frame, text="⇪ 置顶",
            command=self.move_top,
            bg=COLOR_SECONDARY, fg='white',
            font=('Microsoft YaHei UI', 10),
            width=8, height=1,
            relief='flat', cursor='hand2'
        )
        self.btn_move_top.pack(side='left', padx=5)
        self.bind_hover(self.btn_move_top, COLOR_SECONDARY, '#1a252f')

        self.btn_move_bottom = tk.Button(
            sort_frame, text="⇩ 置底",
            command=self.move_bottom,
            bg=COLOR_SECONDARY, fg='white',
            font=('Microsoft YaHei UI', 10),
            width=8, height=1,
            relief='flat', cursor='hand2'
        )
        self.btn_move_bottom.pack(side='left', padx=5)
        self.bind_hover(self.btn_move_bottom, COLOR_SECONDARY, '#1a252f')

        self.btn_reverse = tk.Button(
            sort_frame, text="⇄ 倒置",
            command=self.reverse_order,
            bg=COLOR_PRIMARY, fg='white',
            font=('Microsoft YaHei UI', 10),
            width=8, height=1,
            relief='flat', cursor='hand2'
        )
        self.btn_reverse.pack(side='left', padx=5)
        self.bind_hover(self.btn_reverse, COLOR_PRIMARY, COLOR_HOVER)

        # ===== 4. 设置区 =====
        frame_settings = ttk.Frame(self.root)
        frame_settings.pack(fill='x', padx=20, pady=10)

        settings_frame = tk.Frame(frame_settings, bg=COLOR_BG, padx=10, pady=10)
        settings_frame.pack()

        # 第一行：页面尺寸
        tk.Label(settings_frame, text="PDF页面尺寸:", bg=COLOR_BG, font=('Microsoft YaHei UI', 10)).grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.combo_page_size = ttk.Combobox(settings_frame, values=['A4', '自定义'], state='readonly', width=10)
        self.combo_page_size.current(0)
        self.combo_page_size.grid(row=0, column=1, padx=5, pady=5)
        self.combo_page_size.bind('<<ComboboxSelected>>', self.on_page_size_changed)

        # 自定义尺寸输入框（初始禁用）
        tk.Label(settings_frame, text="宽度(px):", bg=COLOR_BG, font=('Microsoft YaHei UI', 10)).grid(row=0, column=2, sticky='w', padx=(20, 5), pady=5)
        self.entry_width = tk.Entry(settings_frame, width=8)
        self.entry_width.insert(0, "2100")
        self.entry_width.grid(row=0, column=3, padx=5, pady=5)
        self.entry_width.configure(state='disabled')

        tk.Label(settings_frame, text="高度(px):", bg=COLOR_BG, font=('Microsoft YaHei UI', 10)).grid(row=0, column=4, sticky='w', padx=(10, 5), pady=5)
        self.entry_height = tk.Entry(settings_frame, width=8)
        self.entry_height.insert(0, "2970")
        self.entry_height.grid(row=0, column=5, padx=5, pady=5)
        self.entry_height.configure(state='disabled')

        # 第二行：图片缩放方式
        tk.Label(settings_frame, text="图片缩放方式:", bg=COLOR_BG, font=('Microsoft YaHei UI', 10)).grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.combo_scale = ttk.Combobox(settings_frame, values=['适应页面', '原始尺寸'], state='readonly', width=15)
        self.combo_scale.current(0)
        self.combo_scale.grid(row=1, column=1, columnspan=2, sticky='w', padx=5, pady=5)

        # ===== 5. 执行区 =====
        frame_execute = ttk.Frame(self.root)
        frame_execute.pack(fill='x', padx=20, pady=(10, 15))

        execute_frame = tk.Frame(frame_execute, bg=COLOR_BG)
        execute_frame.pack()

        self.btn_convert = tk.Button(
            execute_frame, text="开始转换",
            command=self.convert_to_pdf,
            bg=COLOR_SUCCESS, fg='white',
            font=('Microsoft YaHei UI', 12, 'bold'),
            width=15, height=2,
            relief='flat', cursor='hand2'
        )
        self.btn_convert.pack()
        self.bind_hover(self.btn_convert, COLOR_SUCCESS, '#219a52')

        self.label_status = tk.Label(
            execute_frame, text="就绪",
            bg=COLOR_BG, fg=COLOR_SECONDARY,
            font=('Microsoft YaHei UI', 9)
        )
        self.label_status.pack(pady=(10, 0))

    def bind_hover(self, button, normal_color, hover_color):
        """绑定按钮悬停效果"""
        def on_enter(event):
            button.configure(bg=hover_color)
        def on_leave(event):
            button.configure(bg=normal_color)
        button.bind('<Enter>', on_enter)
        button.bind('<Leave>', on_leave)

    def on_page_size_changed(self, event):
        """页面尺寸选择改变事件"""
        if self.combo_page_size.get() == '自定义':
            self.entry_width.configure(state='normal')
            self.entry_height.configure(state='normal')
        else:
            self.entry_width.configure(state='disabled')
            self.entry_height.configure(state='disabled')

    def add_images(self):
        """添加图片文件"""
        files = filedialog.askopenfilenames(
            title="选择图片文件",
            filetypes=[
                ("图片文件", "*.jpg *.jpeg *.png *.bmp"),
                ("所有文件", "*.*")
            ]
        )

        if files:
            # 过滤支持格式并去重
            new_files = []
            for f in files:
                ext = os.path.splitext(f)[1].lower()
                if ext in SUPPORTED_FORMATS and f not in self.image_files:
                    new_files.append(f)

            if new_files:
                self.image_files.extend(new_files)
                self.update_listbox()
                self.label_status.configure(text=f"已添加 {len(new_files)} 张图片，共 {len(self.image_files)} 张")

    def update_listbox(self):
        """更新列表框显示"""
        self.listbox.delete(0, 'end')
        for filepath in self.image_files:
            filename = os.path.basename(filepath)
            self.listbox.insert('end', filename)

    def clear_list(self):
        """清空列表"""
        if self.image_files:
            if messagebox.askyesno("确认", "确定要清空所有图片吗？"):
                self.image_files = []
                self.update_listbox()
                self.label_status.configure(text="列表已清空")

    def show_context_menu(self, event):
        """显示右键菜单"""
        # 选中点击位置的项
        index = self.listbox.nearest(event.y)
        if index >= 0:
            self.listbox.selection_set(index)
            self.context_menu.post(event.x_root, event.y_root)

    def delete_selected(self):
        """删除选中的项"""
        selected = self.listbox.curselection()
        if selected:
            # 从后往前删除，保持索引正确
            for i in reversed(selected):
                del self.image_files[i]
            self.update_listbox()
            self.label_status.configure(text=f"已删除 {len(selected)} 张图片")

    def get_selected_indices(self):
        """获取选中的索引列表"""
        return list(self.listbox.curselection())

    def move_up(self):
        """上移选中项"""
        indices = self.get_selected_indices()
        if not indices:
            messagebox.showwarning("提示", "请先选择要移动的图片")
            return

        moved = 0
        for i in sorted(indices):
            if i > 0 and (i - 1) not in indices:
                self.image_files[i], self.image_files[i - 1] = self.image_files[i - 1], self.image_files[i]
                moved += 1

        if moved > 0:
            self.update_listbox()
            # 恢复选中状态
            for i in indices:
                if i > 0:
                    self.listbox.selection_set(i - 1)

    def move_down(self):
        """下移选中项"""
        indices = self.get_selected_indices()
        if not indices:
            messagebox.showwarning("提示", "请先选择要移动的图片")
            return

        # 从后往前处理
        moved = 0
        for i in sorted(indices, reverse=True):
            if i < len(self.image_files) - 1 and (i + 1) not in indices:
                self.image_files[i], self.image_files[i + 1] = self.image_files[i + 1], self.image_files[i]
                moved += 1

        if moved > 0:
            self.update_listbox()
            # 恢复选中状态
            for i in indices:
                if i < len(self.image_files) - 1:
                    self.listbox.selection_set(i + 1)

    def move_top(self):
        """置顶选中项"""
        indices = self.get_selected_indices()
        if not indices:
            messagebox.showwarning("提示", "请先选择要移动的图片")
            return

        # 提取选中的文件并移除
        selected_files = [self.image_files[i] for i in indices]
        for i in reversed(indices):
            del self.image_files[i]

        # 插入到开头
        self.image_files = selected_files + self.image_files
        self.update_listbox()

        # 选中这些项
        for i in range(len(selected_files)):
            self.listbox.selection_set(i)

    def move_bottom(self):
        """置底选中项"""
        indices = self.get_selected_indices()
        if not indices:
            messagebox.showwarning("提示", "请先选择要移动的图片")
            return

        # 提取选中的文件并移除
        selected_files = [self.image_files[i] for i in sorted(indices)]
        for i in reversed(indices):
            del self.image_files[i]

        # 追加到末尾
        self.image_files.extend(selected_files)
        self.update_listbox()

        # 选中这些项
        start = len(self.image_files) - len(selected_files)
        for i in range(start, len(self.image_files)):
            self.listbox.selection_set(i)

    def reverse_order(self):
        """倒置选中项的顺序"""
        indices = self.get_selected_indices()
        if not indices:
            messagebox.showwarning("提示", "请先选择要倒置的图片")
            return

        if len(indices) < 2:
            messagebox.showwarning("提示", "至少需要选择2张图片才能倒置")
            return

        # 提取选中的文件
        selected_files = [self.image_files[i] for i in indices]
        # 倒置顺序
        selected_files.reverse()

        # 替换原位置
        for i, idx in enumerate(indices):
            self.image_files[idx] = selected_files[i]

        self.update_listbox()
        # 保持选中状态
        for i in indices:
            self.listbox.selection_set(i)

        self.label_status.configure(text=f"已倒置 {len(indices)} 张图片的顺序")

    def get_page_size(self):
        """获取页面尺寸"""
        if self.combo_page_size.get() == 'A4':
            return (A4_WIDTH, A4_HEIGHT)
        else:
            try:
                width = int(self.entry_width.get())
                height = int(self.entry_height.get())
                return (width, height)
            except ValueError:
                messagebox.showerror("错误", "请输入有效的页面尺寸")
                return (A4_WIDTH, A4_HEIGHT)

    def is_valid_image(self, filepath):
        """检查图片是否有效"""
        try:
            with Image.open(filepath) as img:
                img.verify()
            # 重新打开验证后的图片可能会出问题，需要重新打开
            with Image.open(filepath) as img:
                img.load()
            return True
        except Exception as e:
            logging.error(f"图片损坏或无法读取: {filepath}, 错误: {str(e)}")
            return False

    def convert_to_pdf(self):
        """转换为PDF"""
        if not self.image_files:
            messagebox.showwarning("提示", "请先添加图片文件")
            return

        # 获取输出目录（第一个图片所在目录）
        output_dir = os.path.dirname(self.image_files[0])
        output_path = os.path.join(output_dir, "output.pdf")

        # 检查文件是否已存在
        if os.path.exists(output_path):
            if not messagebox.askyesno("确认", "文件 output.pdf 已存在，是否覆盖？"):
                return

        # 获取页面尺寸和缩放方式
        page_size = self.get_page_size()
        scale_mode = self.combo_scale.get()

        # 验证并处理图片
        valid_images = []
        invalid_count = 0

        self.label_status.configure(text="正在验证图片...")
        self.root.update()

        for filepath in self.image_files:
            if self.is_valid_image(filepath):
                valid_images.append(filepath)
            else:
                invalid_count += 1

        if not valid_images:
            messagebox.showerror("错误", "没有有效的图片文件可以转换")
            return

        # 开始转换
        self.label_status.configure(text="正在转换...")
        self.root.update()

        try:
            import tempfile
            import uuid

            # 处理每张图片
            image_list = []
            for filepath in valid_images:
                img = Image.open(filepath)

                if scale_mode == '适应页面':
                    # 计算适应页面的缩放
                    img_width, img_height = img.size
                    page_width, page_height = page_size

                    # 计算缩放比例
                    scale_w = page_width / img_width
                    scale_h = page_height / img_height
                    scale = min(scale_w, scale_h)

                    # 缩放图片
                    new_width = int(img_width * scale)
                    new_height = int(img_height * scale)

                    img = img.resize((new_width, new_height), Image.LANCZOS)

                # 保存处理后的图片到临时文件
                temp_path = os.path.join(tempfile.gettempdir(), f"{uuid.uuid4()}.png")
                if img.mode == 'RGBA':
                    img.save(temp_path, 'PNG')
                else:
                    img.save(temp_path, 'PNG')

                image_list.append(temp_path)
                img.close()

            # 生成PDF
            with open(output_path, 'wb') as f:
                # 设置页面尺寸 (img2pdf 需要传入 (width, height) 元组)
                f.write(img2pdf.convert(image_list, pagesize=page_size))

            # 清理临时文件
            for temp_path in image_list:
                try:
                    os.remove(temp_path)
                except:
                    pass

            # 转换完成
            success_count = len(valid_images)
            msg = f"转换成功！{success_count} 张图片已保存到 output.pdf"
            if invalid_count > 0:
                msg += f"\n另有 {invalid_count} 张图片因损坏已跳过"
            msg += f"\n文件位置: {output_dir}"

            messagebox.showinfo("成功", msg)

            self.label_status.configure(text="转换完成")

        except Exception as e:
            logging.error(f"PDF转换失败: {str(e)}")
            messagebox.showerror("错误", f"转换失败: {str(e)}")
            self.label_status.configure(text="转换失败")


# ==================== 主程序入口 ====================
def main():
    """主函数"""
    root = tk.Tk()
    app = Photo2PDFApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
