import sys
import json
import os
import logging
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                           QHBoxLayout, QLineEdit, QPushButton, QGridLayout,
                           QDialog, QLabel, QMessageBox, QFileDialog, QSlider,
                           QStyle, QAction, QMenu, QSystemTrayIcon, QToolTip,
                           QStackedWidget, QGroupBox, QCheckBox, QListWidget,
                           QListWidgetItem, QTabWidget, QSplitter, QFrame,
                           QProgressBar, QTextEdit, QComboBox, QColorDialog,
                           QRadioButton, QButtonGroup, QTableWidget, QDateEdit,
                           QHeaderView, QInputDialog)
from PyQt5.QtCore import Qt, QEvent, QTimer, QUrl, QSize, QSettings, QThread, pyqtSignal, QDate
from PyQt5.QtGui import (QIcon, QFont, QPalette, QColor, QDragEnterEvent, QDropEvent,
                         QPixmap, QBrush, QPainter, QImage, QGuiApplication, QScreen,
                         QDoubleValidator)

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("app_log.txt"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class BMICalculator(QMainWindow):
    def __init__(self):
        super().__init__()
        self.user_data = {}
        self.progress_data = {}
        self.current_date = datetime.now().strftime("%Y-%m-%d")
        self.background_image = None
        self.opacity = 1.0
        self.setupStyles()
        self.initUI()
        self.loadUserData()
        
    def setupStyles(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f8f9fa;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #dee2e6;
                border-radius: 8px;
                margin-top: 1ex;
                padding-top: 10px;
                background-color: white;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #2c3e50;
                font-weight: bold;
            }
            QPushButton {
                background-color: #3498db;
                border: none;
                color: white;
                padding: 12px 24px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 14px;
                margin: 5px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
            QLineEdit {
                padding: 8px;
                border: 2px solid #ddd;
                border-radius: 4px;
                font-size: 14px;
                background-color: white;
            }
            QLineEdit:focus {
                border-color: #3498db;
            }
            QLabel {
                color: #2c3e50;
            }
            QComboBox {
                padding: 8px;
                border: 2px solid #ddd;
                border-radius: 4px;
                background-color: white;
                font-size: 14px;
            }
            QComboBox:focus {
                border-color: #3498db;
            }
            QTabWidget::pane {
                border: 1px solid #dee2e6;
                border-radius: 4px;
                background: white;
                margin-top: -1px;
            }
            QTabBar::tab {
                background: #ecf0f1;
                padding: 12px 20px;
                border: 1px solid #bdc3c7;
                border-bottom: none;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background: white;
                border-color: #3498db;
                color: #3498db;
            }
            QTableWidget {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 4px;
                gridline-color: #dee2e6;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QHeaderView::section {
                background-color: #3498db;
                color: white;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
            QProgressBar {
                border: 2px solid #dee2e6;
                border-radius: 5px;
                text-align: center;
                background-color: #f8f9fa;
            }
            QProgressBar::chunk {
                background-color: #27ae60;
                border-radius: 3px;
            }
            QTextEdit {
                border: 2px solid #dee2e6;
                border-radius: 4px;
                background-color: white;
                padding: 8px;
            }
            QDateEdit {
                padding: 8px;
                border: 2px solid #ddd;
                border-radius: 4px;
                background-color: white;
            }
        """)
        
    def initUI(self):
        self.setWindowTitle('BMR计算器 - 专业版')
        self.setGeometry(100, 100, 900, 800)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        central_widget.setLayout(layout)
        
        self.setupMenuBar()
        
        title_label = QLabel("🏋️ BMR与营养计算器 - 专业版")
        title_label.setFont(QFont("Arial", 18, QFont.Bold))
        title_label.setStyleSheet("color: #2c3e50; margin-bottom: 10px;")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        
        self.basic_tab = QWidget()
        self.tabs.addTab(self.basic_tab, "🏃 基础信息")
        self.setupBasicTab()
        
        self.nutrition_tab = QWidget()
        self.tabs.addTab(self.nutrition_tab, "🍎 营养分析")
        self.setupNutritionTab()
        
        self.goal_tab = QWidget()
        self.tabs.addTab(self.goal_tab, "🎯 目标设置")
        self.setupGoalTab()
        
        self.progress_tab = QWidget()
        self.tabs.addTab(self.progress_tab, "📊 进度追踪")
        self.setupProgressTab()
        
        self.recipes_tab = QWidget()
        self.tabs.addTab(self.recipes_tab, "🍽️ 食谱建议")
        self.setupRecipesTab()
        
    def setupMenuBar(self):
        menubar = self.menuBar()
        
        file_menu = menubar.addMenu('📁 文件')
        
        save_action = file_menu.addAction('💾 保存数据')
        save_action.triggered.connect(self.saveUserData)
        
        load_action = file_menu.addAction('📂 加载数据')
        load_action.triggered.connect(self.loadUserDataFromFile)
        
        export_action = file_menu.addAction('📤 导出报告')
        export_action.triggered.connect(self.exportReport)
        
        file_menu.addSeparator()
        
        exit_action = file_menu.addAction('🚪 退出')
        exit_action.triggered.connect(self.close)
        
        tools_menu = menubar.addMenu('🛠️ 工具')
        
        reset_action = tools_menu.addAction('🔄 重置数据')
        reset_action.triggered.connect(self.resetData)
        
        help_menu = menubar.addMenu('❓ 帮助')
        
        about_action = help_menu.addAction('ℹ️ 关于')
        about_action.triggered.connect(self.showAbout)
        
    def setupBasicTab(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        self.basic_tab.setLayout(layout)

        # 性别选择
        gender_group_box = QGroupBox("性别选择")
        gender_layout = QHBoxLayout()
        
        self.male_rb = QRadioButton("👨 男性")
        self.female_rb = QRadioButton("👩 女性")
        self.male_rb.setChecked(True)
        
        self.gender_group = QButtonGroup()
        self.gender_group.addButton(self.male_rb)
        self.gender_group.addButton(self.female_rb)
        
        gender_layout.addWidget(self.male_rb)
        gender_layout.addWidget(self.female_rb)
        gender_layout.addStretch()
        gender_group_box.setLayout(gender_layout)
        
        # 个人信息输入
        info_group = QGroupBox("个人信息")
        info_layout = QVBoxLayout()
        
        input_fields = [
            ("体重 (kg):", "weight_input", "50-100", "70"),
            ("身高 (cm):", "height_input", "160-190", "175"),
            ("年龄:", "age_input", "18-80", "30")
        ]
        
        for label_text, attr_name, placeholder, default in input_fields:
            field_layout = QHBoxLayout()
            field_label = QLabel(label_text)
            field_label.setMinimumWidth(80)
            field_layout.addWidget(field_label)
            field_layout.addStretch()
            
            input_field = QLineEdit()
            input_field.setPlaceholderText(placeholder)
            input_field.setText(default)
            input_field.setValidator(QDoubleValidator(0, 500, 2))
            input_field.setMaximumWidth(150)
            setattr(self, attr_name, input_field)
            
            field_layout.addWidget(input_field)
            info_layout.addLayout(field_layout)
        
        info_group.setLayout(info_layout)
        
        # 活动水平
        activity_group = QGroupBox("活动水平")
        activity_layout = QVBoxLayout()
        
        self.activity_combo = QComboBox()
        activities = [
            "🏢 轻度 (久坐办公，很少运动)",
            "🚶 轻中度 (每周轻度运动1-3天)", 
            "🏃 中度 (每周中度运动3-5天)", 
            "💪 高度 (每周高强度运动6-7天)", 
            "🔥 极高 (体力劳动或专业运动员)"
        ]
        self.activity_combo.addItems(activities)
        activity_layout.addWidget(self.activity_combo)
        activity_group.setLayout(activity_layout)
        
        # 热量目标
        deficit_group = QGroupBox("热量目标")
        deficit_layout = QVBoxLayout()
        
        goal_layout = QHBoxLayout()
        goal_layout.addWidget(QLabel("目标类型:"))
        self.goal_combo = QComboBox()
        self.goal_combo.addItems(["维持体重", "减脂", "增肌"])
        goal_layout.addWidget(self.goal_combo)
        goal_layout.addStretch()
        deficit_layout.addLayout(goal_layout)
        
        deficit_layout.addWidget(QLabel("每日热量缺口/盈余 (千卡):"))
        self.deficit_input = QLineEdit("300")
        self.deficit_input.setValidator(QDoubleValidator(-2000, 2000, 0))
        deficit_layout.addWidget(self.deficit_input)
        
        deficit_note = QLabel("注: 减脂建议300-500缺口，增肌建议300-500盈余")
        deficit_note.setStyleSheet("color: gray; font-size: 10px;")
        deficit_layout.addWidget(deficit_note)
        
        deficit_group.setLayout(deficit_layout)
        
        # 计算按钮
        self.calculate_btn = QPushButton("📊 计算BMR和营养需求")
        self.calculate_btn.clicked.connect(self.calculate)
        
        # 结果显示
        result_group = QGroupBox("计算结果")
        result_layout = QVBoxLayout()
        result_layout.setSpacing(8)
        
        self.bmr_result = QLabel("BMR: ")
        self.bmr_result.setFont(QFont("Arial", 10, QFont.Bold))
        
        self.calorie_result = QLabel("每日消耗热量: ")
        self.calorie_result.setFont(QFont("Arial", 10, QFont.Bold))
        
        self.deficit_result = QLabel("每日摄入目标: ")
        self.deficit_result.setFont(QFont("Arial", 10, QFont.Bold))
        
        result_layout.addWidget(self.bmr_result)
        result_layout.addWidget(self.calorie_result)
        result_layout.addWidget(self.deficit_result)
        result_group.setLayout(result_layout)
        
        layout.addWidget(gender_group_box)
        layout.addWidget(info_group)
        layout.addWidget(activity_group)
        layout.addWidget(deficit_group)
        layout.addWidget(self.calculate_btn)
        layout.addWidget(result_group)
        layout.addStretch()
        
    def setupNutritionTab(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        self.nutrition_tab.setLayout(layout)
        
        nutrition_title = QLabel("🍎 三大营养素分配")
        nutrition_title.setFont(QFont("Arial", 14, QFont.Bold))
        nutrition_title.setAlignment(Qt.AlignCenter)
        layout.addWidget(nutrition_title)
        
        ratio_note = QLabel("基于每日摄入目标的营养分配比例: 50% 碳水化合物, 30% 脂肪, 20% 蛋白质")
        ratio_note.setStyleSheet("color: gray; font-size: 11px;")
        ratio_note.setAlignment(Qt.AlignCenter)
        layout.addWidget(ratio_note)
        
        calorie_group = QGroupBox("热量分配 (千卡)")
        calorie_layout = QVBoxLayout()
        calorie_layout.setSpacing(8)
        
        self.carb_calorie = QLabel("碳水化合物: ")
        self.fat_calorie = QLabel("脂肪: ")
        self.protein_calorie = QLabel("蛋白质: ")
        
        for label in [self.carb_calorie, self.fat_calorie, self.protein_calorie]:
            label.setFont(QFont("Arial", 10))
            calorie_layout.addWidget(label)
        
        calorie_group.setLayout(calorie_layout)
        layout.addWidget(calorie_group)
        
        weight_group = QGroupBox("重量分配 (克)")
        weight_layout = QVBoxLayout()
        weight_layout.setSpacing(8)
        
        self.carb_weight = QLabel("碳水化合物: ")
        self.fat_weight = QLabel("脂肪: ")
        self.protein_weight = QLabel("蛋白质: ")
        
        for label in [self.carb_weight, self.fat_weight, self.protein_weight]:
            label.setFont(QFont("Arial", 10))
            weight_layout.addWidget(label)
        
        weight_note = QLabel("注: 碳水化合物和蛋白质提供4千卡/克，脂肪提供9千卡/克")
        weight_note.setStyleSheet("color: gray; font-size: 10px;")
        weight_layout.addWidget(weight_note)
        
        weight_group.setLayout(weight_layout)
        layout.addWidget(weight_group)
        
        progress_group = QGroupBox("营养目标完成度")
        progress_layout = QVBoxLayout()
        
        self.carb_progress = QProgressBar()
        self.carb_progress.setFormat("碳水化合物: %p%")
        self.fat_progress = QProgressBar()
        self.fat_progress.setFormat("脂肪: %p%")
        self.protein_progress = QProgressBar()
        self.protein_progress.setFormat("蛋白质: %p%")
        
        progress_layout.addWidget(self.carb_progress)
        progress_layout.addWidget(self.fat_progress)
        progress_layout.addWidget(self.protein_progress)
        
        progress_group.setLayout(progress_layout)
        layout.addWidget(progress_group)
        
        intake_group = QGroupBox("今日摄入记录")
        intake_layout = QVBoxLayout()
        
        intake_fields = [
            ("碳水化合物 (g):", "today_carb_input"),
            ("脂肪 (g):", "today_fat_input"),
            ("蛋白质 (g):", "today_protein_input")
        ]
        
        for label_text, attr_name in intake_fields:
            field_layout = QHBoxLayout()
            field_layout.addWidget(QLabel(label_text))
            field_layout.addStretch()
            
            input_field = QLineEdit("0")
            input_field.setValidator(QDoubleValidator(0, 1000, 1))
            input_field.setMaximumWidth(100)
            input_field.textChanged.connect(self.updateProgressBars)
            setattr(self, attr_name, input_field)
            
            field_layout.addWidget(input_field)
            intake_layout.addLayout(field_layout)
        
        intake_group.setLayout(intake_layout)
        layout.addWidget(intake_group)
        
        layout.addStretch()
        
    def setupGoalTab(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        self.goal_tab.setLayout(layout)
        
        goal_group = QGroupBox("🏆 健身目标设置")
        goal_layout = QVBoxLayout()
        
        weekly_goal_layout = QHBoxLayout()
        weekly_goal_layout.addWidget(QLabel("每周目标:"))
        self.weekly_goal_combo = QComboBox()
        self.weekly_goal_combo.addItems(["减重0.5kg", "减重1kg", "维持体重", "增重0.5kg", "增重1kg"])
        weekly_goal_layout.addWidget(self.weekly_goal_combo)
        weekly_goal_layout.addStretch()
        goal_layout.addLayout(weekly_goal_layout)
        
        date_layout = QHBoxLayout()
        date_layout.addWidget(QLabel("目标完成日期:"))
        self.target_date_edit = QDateEdit()
        self.target_date_edit.setDate(QDate.currentDate().addDays(30))
        self.target_date_edit.setCalendarPopup(True)
        date_layout.addWidget(self.target_date_edit)
        date_layout.addStretch()
        goal_layout.addLayout(date_layout)
        
        weight_layout = QHBoxLayout()
        weight_layout.addWidget(QLabel("当前体重 (kg):"))
        self.current_weight_input = QLineEdit()
        self.current_weight_input.setValidator(QDoubleValidator(0, 500, 1))
        weight_layout.addWidget(self.current_weight_input)
        
        weight_layout.addWidget(QLabel("目标体重 (kg):"))
        self.target_weight_input = QLineEdit()
        self.target_weight_input.setValidator(QDoubleValidator(0, 500, 1))
        weight_layout.addWidget(self.target_weight_input)
        
        goal_layout.addLayout(weight_layout)
        
        goal_group.setLayout(goal_layout)
        layout.addWidget(goal_group)
        
        calculate_goal_btn = QPushButton("📈 计算目标进度")
        calculate_goal_btn.clicked.connect(self.calculateGoalProgress)
        layout.addWidget(calculate_goal_btn)
        
        progress_group = QGroupBox("📊 目标进度")
        progress_layout = QVBoxLayout()
        
        self.goal_progress_label = QLabel("请设置目标并计算进度")
        self.goal_progress_bar = QProgressBar()
        self.goal_progress_bar.setVisible(False)
        
        self.daily_calorie_goal = QLabel("")
        self.weeks_remaining = QLabel("")
        
        progress_layout.addWidget(self.goal_progress_label)
        progress_layout.addWidget(self.goal_progress_bar)
        progress_layout.addWidget(self.daily_calorie_goal)
        progress_layout.addWidget(self.weeks_remaining)
        
        progress_group.setLayout(progress_layout)
        layout.addWidget(progress_group)
        
        layout.addStretch()
        
    def setupProgressTab(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        self.progress_tab.setLayout(layout)
        
        record_group = QGroupBox("📝 记录今日进度")
        record_layout = QVBoxLayout()
        
        date_layout = QHBoxLayout()
        date_layout.addWidget(QLabel("记录日期:"))
        self.progress_date_edit = QDateEdit()
        self.progress_date_edit.setDate(QDate.currentDate())
        self.progress_date_edit.setCalendarPopup(True)
        date_layout.addWidget(self.progress_date_edit)
        date_layout.addStretch()
        record_layout.addLayout(date_layout)
        
        weight_layout = QHBoxLayout()
        weight_layout.addWidget(QLabel("今日体重 (kg):"))
        self.today_weight_input = QLineEdit()
        self.today_weight_input.setValidator(QDoubleValidator(0, 500, 1))
        weight_layout.addWidget(self.today_weight_input)
        record_layout.addLayout(weight_layout)
        
        save_progress_btn = QPushButton("💾 保存进度记录")
        save_progress_btn.clicked.connect(self.saveProgress)
        record_layout.addWidget(save_progress_btn)
        
        record_group.setLayout(record_layout)
        layout.addWidget(record_group)
        
        history_group = QGroupBox("📈 进度历史")
        history_layout = QVBoxLayout()
        
        self.progress_table = QTableWidget()
        self.progress_table.setColumnCount(3)
        self.progress_table.setHorizontalHeaderLabels(["日期", "体重 (kg)", "变化"])
        self.progress_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        history_layout.addWidget(self.progress_table)
        history_group.setLayout(history_layout)
        layout.addWidget(history_group)
        
        self.loadProgressData()
        
    def loadProgressData(self):
        """加载进度数据到表格"""
        try:
            self.progress_table.setRowCount(0)
            
            sorted_dates = sorted(self.progress_data.keys())
            
            for i, date in enumerate(sorted_dates):
                weight = self.progress_data[date]
                
                self.progress_table.insertRow(i)
                self.progress_table.setItem(i, 0, QTableWidgetItem(date))
                self.progress_table.setItem(i, 1, QTableWidgetItem(f"{weight:.1f}"))
                
                if i > 0:
                    prev_weight = self.progress_data[sorted_dates[i-1]]
                    change = weight - prev_weight
                    change_text = f"{change:+.1f}kg"
                    self.progress_table.setItem(i, 2, QTableWidgetItem(change_text))
                    
        except Exception as e:
            logger.error(f"加载进度数据失败: {str(e)}")
    
    def setupRecipesTab(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        self.recipes_tab.setLayout(layout)
        
        recipes_group = QGroupBox("🍽️ 个性化食谱建议")
        recipes_layout = QVBoxLayout()
        
        preference_layout = QHBoxLayout()
        preference_layout.addWidget(QLabel("饮食偏好:"))
        self.diet_preference_combo = QComboBox()
        self.diet_preference_combo.addItems(["无限制", "素食", "低碳水", "高蛋白", "低脂肪"])
        preference_layout.addWidget(self.diet_preference_combo)
        preference_layout.addStretch()
        recipes_layout.addLayout(preference_layout)
        
        generate_btn = QPushButton("🎲 生成食谱建议")
        generate_btn.clicked.connect(self.generateRecipes)
        recipes_layout.addWidget(generate_btn)
        
        self.recipes_text = QTextEdit()
        self.recipes_text.setReadOnly(True)
        self.recipes_text.setMinimumHeight(300)
        recipes_layout.addWidget(self.recipes_text)
        
        recipes_group.setLayout(recipes_layout)
        layout.addWidget(recipes_group)
        
        example_group = QGroupBox("📋 示例食谱")
        example_layout = QVBoxLayout()
        
        example_text = QTextEdit()
        example_text.setReadOnly(True)
        example_text.setHtml("""
        <h3>高蛋白早餐示例 (约400千卡)</h3>
        <ul>
            <li>鸡蛋白 x4 (68千卡)</li>
            <li>全麦吐司 x2 (140千卡)</li>
            <li>牛油果 1/4个 (80千卡)</li>
            <li>低脂牛奶 200ml (100千卡)</li>
        </ul>
        
        <h3>均衡午餐示例 (约600千卡)</h3>
        <ul>
            <li>鸡胸肉 150g (165千卡)</li>
            <li>糙米饭 150g (195千卡)</li>
            <li>蔬菜沙拉 200g (60千卡)</li>
            <li>橄榄油 1汤匙 (120千卡)</li>
        </ul>
        
        <h3>轻食晚餐示例 (约500千卡)</h3>
        <ul>
            <li>三文鱼 120g (240千卡)</li>
            <li>烤蔬菜 250g (100千卡)</li>
            <li>藜麦 100g (120千卡)</li>
            <li>坚果 20g (40千卡)</li>
        </ul>
        """)
        example_layout.addWidget(example_text)
        
        example_group.setLayout(example_layout)
        layout.addWidget(example_group)
        
    def calculate(self):
        try:
            weight = float(self.weight_input.text())
            height = float(self.height_input.text())
            age = float(self.age_input.text())
            deficit = float(self.deficit_input.text())
            
            goal_type = self.goal_combo.currentText()
            if goal_type == "增肌":
                deficit = -deficit
            
            if self.male_rb.isChecked():
                bmr = 88.362 + (13.397 * weight) + (4.799 * height) - (5.677 * age)
            else:
                bmr = 447.593 + (9.247 * weight) + (3.098 * height) - (4.330 * age)
            
            activity_index = self.activity_combo.currentIndex()
            activity_factors = [1.2, 1.375, 1.55, 1.725, 1.9]
            activity_factor = activity_factors[activity_index]
            
            daily_calories = bmr * activity_factor
            daily_intake = daily_calories + deficit
            
            self.bmr_result.setText(f"BMR: {bmr:.2f} 千卡/天")
            self.calorie_result.setText(f"每日消耗热量: {daily_calories:.2f} 千卡/天")
            self.deficit_result.setText(f"每日摄入目标: {daily_intake:.2f} 千卡/天")
            
            self.calculateNutrition(daily_intake)
            
            self.user_data = {
                'gender': 'male' if self.male_rb.isChecked() else 'female',
                'weight': weight,
                'height': height,
                'age': age,
                'activity_level': activity_index,
                'goal_type': goal_type,
                'deficit': deficit,
                'bmr': bmr,
                'daily_calories': daily_calories,
                'daily_intake': daily_intake
            }
            
        except ValueError:
            QMessageBox.warning(self, "输入错误", "请输入有效的数字值")
    
    def calculateNutrition(self, daily_intake):
        carb_cal = daily_intake * 0.5
        fat_cal = daily_intake * 0.3
        protein_cal = daily_intake * 0.2
        
        carb_g = carb_cal / 4
        fat_g = fat_cal / 9
        protein_g = protein_cal / 4
        
        self.carb_calorie.setText(f"碳水化合物: {carb_cal:.2f} 千卡 (50%)")
        self.fat_calorie.setText(f"脂肪: {fat_cal:.2f} 千卡 (30%)")
        self.protein_calorie.setText(f"蛋白质: {protein_cal:.2f} 千卡 (20%)")
        
        self.carb_weight.setText(f"碳水化合物: {carb_g:.2f} 克")
        self.fat_weight.setText(f"脂肪: {fat_g:.2f} 克")
        self.protein_weight.setText(f"蛋白质: {protein_g:.2f} 克")
        
        self.user_data.update({
            'carb_cal': carb_cal,
            'fat_cal': fat_cal,
            'protein_cal': protein_cal,
            'carb_g': carb_g,
            'fat_g': fat_g,
            'protein_g': protein_g
        })
    
    def updateProgressBars(self):
        try:
            today_carb = float(self.today_carb_input.text()) if self.today_carb_input.text() else 0
            today_fat = float(self.today_fat_input.text()) if self.today_fat_input.text() else 0
            today_protein = float(self.today_protein_input.text()) if self.today_protein_input.text() else 0
            
            carb_target = self.user_data.get('carb_g', 0)
            fat_target = self.user_data.get('fat_g', 0)
            protein_target = self.user_data.get('protein_g', 0)
            
            if carb_target > 0:
                self.carb_progress.setValue(int(min(today_carb / carb_target * 100, 100)))
            if fat_target > 0:
                self.fat_progress.setValue(int(min(today_fat / fat_target * 100, 100)))
            if protein_target > 0:
                self.protein_progress.setValue(int(min(today_protein / protein_target * 100, 100)))
                
        except ValueError:
            pass
    
    def calculateGoalProgress(self):
        try:
            current_weight = float(self.current_weight_input.text())
            target_weight = float(self.target_weight_input.text())
            target_date = self.target_date_edit.date().toPyDate()
            
            today = datetime.now().date()
            weeks = (target_date - today).days / 7
            
            if weeks <= 0:
                QMessageBox.warning(self, "日期错误", "目标日期必须晚于今天")
                return
            
            weight_diff = target_weight - current_weight
            weekly_change = weight_diff / weeks
            
            daily_calorie_adjustment = (weekly_change * 7700) / 7
            
            self.goal_progress_label.setText(f"目标: {'减重' if weight_diff < 0 else '增重'} {abs(weight_diff):.1f}kg")
            self.goal_progress_bar.setVisible(True)
            self.goal_progress_bar.setValue(int((current_weight / target_weight) * 100 if weight_diff > 0 else 100))
            
            self.daily_calorie_goal.setText(f"每日需要 {'减少' if weight_diff < 0 else '增加'} {abs(daily_calorie_adjustment):.0f} 千卡")
            self.weeks_remaining.setText(f"剩余时间: {weeks:.1f} 周")
            
        except ValueError:
            QMessageBox.warning(self, "输入错误", "请输入有效的体重值")
    
    def saveProgress(self):
        try:
            date = self.progress_date_edit.date().toString("yyyy-MM-dd")
            weight = float(self.today_weight_input.text())
            
            self.progress_data[date] = weight
            self.updateProgressTable()
            self.today_weight_input.clear()
            
            QMessageBox.information(self, "成功", "进度记录已保存")
            
        except ValueError:
            QMessageBox.warning(self, "输入错误", "请输入有效的体重值")
    
    def generateRecipes(self):
        preference = self.diet_preference_combo.currentText()
        
        recipes = {
            "无限制": """
            <h3>推荐食谱 - 均衡饮食</h3>
            <b>早餐:</b> 全麦吐司 + 鸡蛋 + 牛油果 + 牛奶<br>
            <b>午餐:</b> 糙米饭 + 鸡胸肉 + 蔬菜沙拉<br>
            <b>晚餐:</b> 三文鱼 + 烤蔬菜 + 藜麦<br>
            <b>加餐:</b> 希腊酸奶 + 坚果
            """,
            "素食": """
            <h3>推荐食谱 - 素食</h3>
            <b>早餐:</b> 燕麦粥 + 坚果 + 水果<br>
            <b>午餐:</b> 豆腐炒饭 + 蔬菜汤<br>
            <b>晚餐:</b> 扁豆咖喱 + 糙米饭<br>
            <b>加餐:</b> 豆奶 + 能量棒
            """,
            "低碳水": """
            <h3>推荐食谱 - 低碳水</h3>
            <b>早餐:</b> 鸡蛋 + 培根 + 菠菜<br>
            <b>午餐:</b> 沙拉 + 鸡胸肉 + 橄榄油<br>
            <b>晚餐:</b> 牛排 + 花椰菜米饭<br>
            <b>加餐:</b> 奶酪 + 坚果
            """,
            "高蛋白": """
            <h3>推荐食谱 - 高蛋白</h3>
            <b>早餐:</b> 蛋白煎饼 + 希腊酸奶<br>
            <b>午餐:</b> 金枪鱼沙拉 + 鸡蛋<br>
            <b>晚餐:</b> 烤鸡 + 扁豆<br>
            <b>加餐:</b> 蛋白奶昔
            """,
            "低脂肪": """
            <h3>推荐食谱 - 低脂肪</h3>
            <b>早餐:</b> 燕麦 + 脱脂牛奶 + 水果<br>
            <b>午餐:</b> 蒸鱼 + 蔬菜 + 糙米饭<br>
            <b>晚餐:</b> 火鸡胸肉 + 烤蔬菜<br>
            <b>加餐:</b> 低脂酸奶
            """
        }
        
        self.recipes_text.setHtml(recipes.get(preference, "请选择饮食偏好"))
    
    def saveUserData(self):
        try:
            data = {
                'user_data': self.user_data,
                'progress_data': self.progress_data,
                'save_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            file_path, _ = QFileDialog.getSaveFileName(
                self, "保存数据", "bmr_data.json", "JSON Files (*.json)"
            )
            
            if file_path:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                
                QMessageBox.information(self, "成功", "数据已保存")
                
        except Exception as e:
            QMessageBox.warning(self, "错误", f"保存失败: {str(e)}")
    
    def loadUserDataFromFile(self):
        try:
            file_path, _ = QFileDialog.getOpenFileName(
                self, "加载数据", "", "JSON Files (*.json)"
            )
            
            if file_path:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                self.user_data = data.get('user_data', {})
                self.progress_data = data.get('progress_data', {})
                
                self.updateUIFromData()
                self.loadProgressData()
                
                QMessageBox.information(self, "成功", "数据已加载")
                
        except Exception as e:
            QMessageBox.warning(self, "错误", f"加载失败: {str(e)}")
    
    def loadUserData(self):
        try:
            if os.path.exists('bmr_data.json'):
                with open('bmr_data.json', 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                self.user_data = data.get('user_data', {})
                self.progress_data = data.get('progress_data', {})
                
                self.updateUIFromData()
                self.loadProgressData()
                
        except:
            pass
    
    def updateUIFromData(self):
        if self.user_data:
            if self.user_data.get('gender') == 'male':
                self.male_rb.setChecked(True)
            else:
                self.female_rb.setChecked(True)
            
            self.weight_input.setText(str(self.user_data.get('weight', '')))
            self.height_input.setText(str(self.user_data.get('height', '')))
            self.age_input.setText(str(self.user_data.get('age', '')))
            
            activity_index = self.user_data.get('activity_level', 0)
            self.activity_combo.setCurrentIndex(activity_index)
            
            goal_type = self.user_data.get('goal_type', '维持体重')
            index = self.goal_combo.findText(goal_type)
            if index >= 0:
                self.goal_combo.setCurrentIndex(index)
            
            deficit = self.user_data.get('deficit', 0)
            self.deficit_input.setText(str(abs(deficit)))
            
            if all(key in self.user_data for key in ['weight', 'height', 'age']):
                self.calculate()
    
    def exportReport(self):
        try:
            if not self.user_data:
                QMessageBox.warning(self, "错误", "没有数据可导出")
                return
            
            report = f"""
            BMR与营养分析报告
            =================
            
            生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
            
            基本信息:
            ---------
            性别: {'男性' if self.user_data.get('gender') == 'male' else '女性'}
            体重: {self.user_data.get('weight', 0):.1f} kg
            身高: {self.user_data.get('height', 0):.1f} cm
            年龄: {self.user_data.get('age', 0):.0f} 岁
            活动水平: {self.activity_combo.currentText()}
            
            计算结果:
            ---------
            BMR: {self.user_data.get('bmr', 0):.2f} 千卡/天
            每日消耗热量: {self.user_data.get('daily_calories', 0):.2f} 千卡/天
            每日摄入目标: {self.user_data.get('daily_intake', 0):.2f} 千卡/天
            
            营养分配:
            ---------
            碳水化合物: {self.user_data.get('carb_cal', 0):.2f} 千卡 ({self.user_data.get('carb_g', 0):.2f} 克)
            脂肪: {self.user_data.get('fat_cal', 0):.2f} 千卡 ({self.user_data.get('fat_g', 0):.2f} 克)
            蛋白质: {self.user_data.get('protein_cal', 0):.2f} 千卡 ({self.user_data.get('protein_g', 0):.2f} 克)
            
            进度记录:
            ---------
            """
            
            for date, weight in sorted(self.progress_data.items()):
                report += f"{date}: {weight:.1f} kg\n"
            
            file_path, _ = QFileDialog.getSaveFileName(
                self, "导出报告", "bmr_report.txt", "Text Files (*.txt)"
            )
            
            if file_path:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(report)
                
                QMessageBox.information(self, "成功", "报告已导出")
                
        except Exception as e:
            QMessageBox.warning(self, "错误", f"导出失败: {str(e)}")
    
    def resetData(self):
        reply = QMessageBox.question(
            self, "确认重置", "确定要重置所有数据吗？此操作不可撤销。",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.user_data = {}
            self.progress_data = {}
            
            self.weight_input.clear()
            self.height_input.clear()
            self.age_input.clear()
            self.deficit_input.setText("300")
            self.activity_combo.setCurrentIndex(0)
            self.goal_combo.setCurrentIndex(0)
            self.male_rb.setChecked(True)
            
            self.bmr_result.setText("BMR: ")
            self.calorie_result.setText("每日消耗热量: ")
            self.deficit_result.setText("每日摄入目标: ")
            
            self.progress_table.setRowCount(0)
            
            QMessageBox.information(self, "成功", "数据已重置")
    
    def showAbout(self):
        about_text = """
        <h3>BMR计算器 - 专业版</h3>
        <p>版本: 2.0</p>
        <p>功能:</p>
        <ul>
            <li>BMR和每日热量消耗计算</li>
            <li>三大营养素分配计算</li>
            <li>进度追踪和记录</li>
            <li>目标设置和进度计算</li>
            <li>个性化食谱建议</li>
            <li>数据导入导出</li>
        </ul>
        <p>基于Harris-Benedict公式计算BMR</p>
        """
        
        QMessageBox.about(self, "关于", about_text)
    
    def closeEvent(self, event):
        try:
            data = {
                'user_data': self.user_data,
                'progress_data': self.progress_data,
                'save_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            with open('bmr_data.json', 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                
        except:
            pass
        
        event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    calculator = BMICalculator()
    calculator.show()
    sys.exit(app.exec_())
