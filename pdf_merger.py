import sys
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QListWidget, QListWidgetItem,
                             QFileDialog, QLabel, QMessageBox, QProgressBar)
from PyQt5.QtCore import Qt, QMimeData, QUrl
from PyQt5.QtGui import QDragEnterEvent, QDropEvent
from PyPDF2 import PdfMerger

class PDFListWidget(QListWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setDragDropMode(QListWidget.InternalMove)
        self.setSelectionMode(QListWidget.ExtendedSelection)
        
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)
            
    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event)
            
    def dropEvent(self, event: QDropEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            pdf_files = []
            for url in event.mimeData().urls():
                file_path = url.toLocalFile()
                if file_path.lower().endswith('.pdf'):
                    pdf_files.append(file_path)
            
            if pdf_files:
                self.parent().parent().add_pdf_files(pdf_files)
        else:
            super().dropEvent(event)

class PDFMergerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.pdf_files = []
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle('PDF合并工具')
        self.setGeometry(100, 100, 800, 600)
        
        # 创建中央部件和布局
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # 标题
        title_label = QLabel('PDF文件合并工具')
        title_label.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #333;
                padding: 10px;
            }
        """)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # 说明文字
        desc_label = QLabel('拖拽PDF文件到下方列表，或点击"添加文件"按钮选择文件\n可以通过拖拽调整文件合并顺序')
        desc_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                color: #666;
                padding: 5px;
            }
        """)
        desc_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(desc_label)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        
        self.add_files_btn = QPushButton('添加文件')
        self.add_files_btn.clicked.connect(self.select_pdf_files)
        self.add_files_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        
        self.remove_files_btn = QPushButton('删除选中')
        self.remove_files_btn.clicked.connect(self.remove_selected_files)
        self.remove_files_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
        """)
        
        self.clear_all_btn = QPushButton('清空列表')
        self.clear_all_btn.clicked.connect(self.clear_all_files)
        self.clear_all_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff9800;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #e68900;
            }
        """)
        
        button_layout.addWidget(self.add_files_btn)
        button_layout.addWidget(self.remove_files_btn)
        button_layout.addWidget(self.clear_all_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        # PDF文件列表
        self.pdf_list = PDFListWidget()
        self.pdf_list.setStyleSheet("""
            QListWidget {
                border: 2px dashed #ccc;
                border-radius: 8px;
                background-color: #f9f9f9;
                padding: 10px;
                font-size: 14px;
            }
            QListWidget::item {
                padding: 8px;
                margin: 2px;
                border-radius: 4px;
                background-color: white;
                border: 1px solid #ddd;
            }
            QListWidget::item:hover {
                background-color: #e3f2fd;
            }
            QListWidget::item:selected {
                background-color: #2196F3;
                color: white;
            }
        """)
        layout.addWidget(self.pdf_list)
        
        # 合并按钮
        self.merge_btn = QPushButton('合并PDF文件')
        self.merge_btn.clicked.connect(self.merge_pdfs)
        self.merge_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 6px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:disabled {
                background-color: #ccc;
                color: #666;
            }
        """)
        layout.addWidget(self.merge_btn)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #ddd;
                border-radius: 4px;
                text-align: center;
                height: 20px;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 4px;
            }
        """)
        layout.addWidget(self.progress_bar)
        
        self.update_merge_button_state()
        
    def select_pdf_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, 
            '选择PDF文件', 
            '', 
            'PDF文件 (*.pdf)'
        )
        if files:
            self.add_pdf_files(files)
            
    def add_pdf_files(self, files):
        for file_path in files:
            if file_path not in self.pdf_files:
                self.pdf_files.append(file_path)
                file_name = os.path.basename(file_path)
                item = QListWidgetItem(file_name)
                item.setData(Qt.UserRole, file_path)
                self.pdf_list.addItem(item)
        
        self.update_merge_button_state()
        
    def remove_selected_files(self):
        selected_items = self.pdf_list.selectedItems()
        for item in selected_items:
            row = self.pdf_list.row(item)
            self.pdf_list.takeItem(row)
            file_path = item.data(Qt.UserRole)
            if file_path in self.pdf_files:
                self.pdf_files.remove(file_path)
        
        self.update_merge_button_state()
        
    def clear_all_files(self):
        self.pdf_list.clear()
        self.pdf_files.clear()
        self.update_merge_button_state()
        
    def update_merge_button_state(self):
        self.merge_btn.setEnabled(self.pdf_list.count() > 1)
        
    def get_ordered_pdf_files(self):
        ordered_files = []
        for i in range(self.pdf_list.count()):
            item = self.pdf_list.item(i)
            file_path = item.data(Qt.UserRole)
            ordered_files.append(file_path)
        return ordered_files
        
    def merge_pdfs(self):
        if self.pdf_list.count() < 2:
            QMessageBox.warning(self, '提示', '请至少添加2个PDF文件才能合并')
            return
            
        # 选择保存位置
        save_path, _ = QFileDialog.getSaveFileName(
            self,
            '保存合并后的PDF文件',
            'merged.pdf',
            'PDF文件 (*.pdf)'
        )
        
        if not save_path:
            return
            
        try:
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)
            self.merge_btn.setEnabled(False)
            
            merger = PdfMerger()
            ordered_files = self.get_ordered_pdf_files()
            
            # 添加所有PDF文件
            for i, pdf_file in enumerate(ordered_files):
                merger.append(pdf_file)
                progress = int((i + 1) / len(ordered_files) * 100)
                self.progress_bar.setValue(progress)
                QApplication.processEvents()
            
            # 写入合并后的文件
            merger.write(save_path)
            merger.close()
            
            self.progress_bar.setValue(100)
            QMessageBox.information(
                self, 
                '成功', 
                f'PDF文件合并成功！\n保存位置：{save_path}'
            )
            
        except Exception as e:
            QMessageBox.critical(
                self, 
                '错误', 
                f'PDF合并失败：\n{str(e)}'
            )
        finally:
            self.progress_bar.setVisible(False)
            self.merge_btn.setEnabled(True)
            self.update_merge_button_state()

def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # 设置应用程序样式
    app.setStyleSheet("""
        QMainWindow {
            background-color: #f5f5f5;
        }
    """)
    
    merger_app = PDFMergerApp()
    merger_app.show()
    
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()