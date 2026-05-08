#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
PDF Merger GUI
使用 Tkinter + PyPDF2 实现的 PDF 合并工具

功能：
- 添加多个 PDF 文件
- 调整合并顺序（上移 / 下移）
- 删除选中文件
- 一键合并为一个 PDF

依赖：
    pip install PyPDF2

作者: Harry Ye
"""

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
from PyPDF2 import PdfMerger
from tkinterdnd2 import DND_FILES, TkinterDnD

class PDFMergerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("PDF 合并工具")
        self.root.geometry("700x500")
        self.root.minsize(600, 400)

        self.pdf_files: list[str] = []

        self.build_ui()

    def build_ui(self) -> None:
        title = tk.Label(
            self.root,
            text="PDF 合并工具",
            font=("Arial", 18, "bold")
        )
        title.pack(pady=10)

        subtitle = tk.Label(
            self.root,
            text="添加 PDF 文件，调整顺序后点击“合并 PDF”",
            font=("Arial", 10)
        )
        subtitle.pack(pady=5)

        main_frame = tk.Frame(self.root)
        main_frame.pack(fill="both", expand=True, padx=15, pady=10)

        list_frame = tk.Frame(main_frame)
        list_frame.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")

        self.listbox = tk.Listbox(
            list_frame,
            selectmode=tk.EXTENDED,
            font=("Arial", 10),
            yscrollcommand=scrollbar.set
        )
        self.listbox.pack(fill="both", expand=True)
        scrollbar.config(command=self.listbox.yview)

        # 启用拖拽
        self.listbox.drop_target_register(DND_FILES)
        self.listbox.dnd_bind("<<Drop>>", self.drop_files)

        button_frame = tk.Frame(main_frame)
        button_frame.pack(side="right", fill="y", padx=(10, 0))

        tk.Button(
            button_frame,
            text="添加 PDF",
            width=14,
            command=self.add_files
        ).pack(pady=5)

        tk.Button(
            button_frame,
            text="删除选中",
            width=14,
            command=self.remove_selected
        ).pack(pady=5)

        tk.Button(
            button_frame,
            text="上移",
            width=14,
            command=self.move_up
        ).pack(pady=5)

        tk.Button(
            button_frame,
            text="下移",
            width=14,
            command=self.move_down
        ).pack(pady=5)

        tk.Button(
            button_frame,
            text="清空列表",
            width=14,
            command=self.clear_all
        ).pack(pady=5)

        tk.Button(
            self.root,
            text="合并 PDF",
            font=("Arial", 12, "bold"),
            bg="#4CAF50",
            fg="white",
            padx=20,
            pady=10,
            command=self.merge_pdfs
        ).pack(pady=15)

    def refresh_listbox(self) -> None:
        self.listbox.delete(0, tk.END)

        if not self.pdf_files:
            self.listbox.insert(tk.END, "把 PDF 文件拖到这里")
            self.listbox.itemconfig(0, fg="gray")
            return

        for i, file_path in enumerate(self.pdf_files, start=1):
            self.listbox.insert(tk.END, f"{i}. {Path(file_path).name}")

    def add_pdf_file(self, file_path):
        path = Path(file_path)

        if not path.exists():
            return

        if path.suffix.lower() != ".pdf":
            return

        full_path = str(path.resolve())

        if full_path not in self.pdf_files:
            self.pdf_files.append(full_path)

    def add_files(self) -> None:
        files = filedialog.askopenfilenames(
            title="选择 PDF 文件",
            filetypes=[("PDF files", "*.pdf")]
        )
        if not files:
            return

        for file_path in files:
            if file_path not in self.pdf_files:
                self.pdf_files.append(file_path)

        self.refresh_listbox()

    def drop_files(self, event):
        dropped_files = self.root.tk.splitlist(event.data)

        for file_path in dropped_files:
            self.add_pdf_file(file_path)

        self.refresh_listbox()

    def remove_selected(self) -> None:
        if not self.pdf_files:
            return
        selected_indices = list(self.listbox.curselection())
        if not selected_indices:
            messagebox.showwarning("提示", "请先选择要删除的文件。")
            return

        for index in reversed(selected_indices):
            del self.pdf_files[index]

        self.refresh_listbox()

    def move_up(self) -> None:
        selected_indices = list(self.listbox.curselection())
        if not selected_indices:
            return

        for index in selected_indices:
            if index > 0:
                self.pdf_files[index], self.pdf_files[index - 1] = (
                    self.pdf_files[index - 1],
                    self.pdf_files[index],
                )

        self.refresh_listbox()

        for index in selected_indices:
            if index > 0:
                self.listbox.selection_set(index - 1)

    def move_down(self) -> None:
        selected_indices = list(self.listbox.curselection())
        if not selected_indices:
            return

        for index in reversed(selected_indices):
            if index < len(self.pdf_files) - 1:
                self.pdf_files[index], self.pdf_files[index + 1] = (
                    self.pdf_files[index + 1],
                    self.pdf_files[index],
                )

        self.refresh_listbox()

        for index in selected_indices:
            if index < len(self.pdf_files) - 1:
                self.listbox.selection_set(index + 1)

    def clear_all(self) -> None:
        self.pdf_files.clear()
        self.refresh_listbox()

    def merge_pdfs(self) -> None:
        if len(self.pdf_files) < 2:
            messagebox.showwarning("提示", "至少需要选择两个 PDF 文件。")
            return

        output_path = filedialog.asksaveasfilename(
            title="保存合并后的 PDF",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile="merged.pdf"
        )

        if not output_path:
            return

        merger = PdfMerger()

        try:
            for pdf_file in self.pdf_files:
                merger.append(pdf_file)

            merger.write(output_path)
            merger.close()

            messagebox.showinfo("成功", f"PDF 合并完成：\n{output_path}")

        except Exception as e:
            messagebox.showerror("错误", f"合并失败：\n{e}")


def main() -> None:
    root = TkinterDnD.Tk()
    app = PDFMergerApp(root)
    app.refresh_listbox()
    root.mainloop()


if __name__ == "__main__":
    main()