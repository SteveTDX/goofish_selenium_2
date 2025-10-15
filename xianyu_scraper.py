import os
import time
from datetime import datetime, timedelta
import pandas as pd
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import schedule

# 初始化数据存储
def init_dataframe():
    return pd.DataFrame(columns=['category', 'keyword', 'img', 'goods_title', 'goods_province'])

# 配置浏览器并实现cookies持久化
def get_browser():
    # 设置Edge浏览器选项
    options = webdriver.EdgeOptions()
    # 启用cookies持久化
    user_data_dir = os.path.join(os.getcwd(), "edge_profile")
    options.add_argument(f"user-data-dir={user_data_dir}")
    
    # 指定webdriver路径
    driver_path = os.path.join(os.getcwd(), "edgedriver_win64", "msedgedriver.exe")
    service = Service(driver_path)
    
    # 初始化浏览器
    browser = webdriver.Edge(service=service, options=options)
    browser.maximize_window()
    return browser

# 主爬虫函数
def scrape_xianyu():
    # 初始化数据
    search_dict = {"化妆品": ["化妆品", '迪奥', '娇兰', '海蓝之谜', '赫莲娜', '莱珀妮', '希思黎', '雅诗兰黛'], "手机": ["苹果", "iphone"]}
    df = init_dataframe()
    
    try:
        # 获取浏览器实例
        browser = get_browser()
        
        # 遍历搜索字典
        for k, v in search_dict.items():
            # 遍历关键词列表
            for u in v:
                # 存储当前关键词的结果
                imgs = []
                goods_titles = []
                goods_provinces = []
                
                try:
                    # 打开闲鱼网
                    browser.get("https://goofish.com")
                    # 等待页面加载
                    time.sleep(25)
                    # 搜索框输入
                    search_input = WebDriverWait(browser, 10).until(
                        EC.presence_of_element_located((By.CLASS_NAME, "search-input--WY2l9QD3"))
                    )
                    search_input.clear()
                    search_input.send_keys(f"海南 {u}")
                    
                    # 点击搜索按钮
                    search_button = WebDriverWait(browser, 10).until(
                        EC.element_to_be_clickable((By.CLASS_NAME, "search-icon--bewLHteU"))
                    )
                    search_button.click()
                    
                    # 等待搜索结果加载完成
                    WebDriverWait(browser, 10).until(
                        EC.presence_of_element_located((By.CLASS_NAME, "search-select-title--zzthyzLG"))
                    )
                    
                    # 点击时间筛选下拉菜单
                    filter_titles = browser.find_elements(By.CLASS_NAME, 'search-select-title--zzthyzLG')
                    for title in filter_titles:
                        if title.text == '新发布':
                            print("找到新发布")
                            title.click()
                            break
                    
                    # 等待筛选选项加载
                    WebDriverWait(browser, 10).until(
                        EC.presence_of_element_located((By.CLASS_NAME, 'search-select-item--H_AJBURX'))
                    )
        
                    # 查找并点击"7天内"选项
                    filter_items = browser.find_elements(By.CLASS_NAME, 'search-select-item--H_AJBURX')
                    for item in filter_items:
                        print("a"+item.text+"a")
                        if item.text == '7天内':
                            print(item.text)
                            item.click()
                            break
                    
                    # 等待筛选结果加载
                    time.sleep(5)
                    WebDriverWait(browser, 10).until(
                        EC.presence_of_element_located((By.CLASS_NAME, 'search-pagination-page-box--AbqmJFFp'))
                    )
                    
                    # 获取最大页数
                    pagination_elements = browser.find_elements(By.CLASS_NAME, "search-pagination-page-box--AbqmJFFp")
                    # print("最大页数",pagination_elements)
                    page_numbers = []
                    for element in pagination_elements:
                        try:
                            page_num = int(element.text)
                            page_numbers.append(page_num)
                        except ValueError:
                            continue
                    max_page = max(page_numbers) if page_numbers else 1
                    print("max_page",max_page)
                    current_page = 1
                    
                    # 遍历所有页面
                    while current_page <= max_page:
                        # 获取当前页面所有商品
                        WebDriverWait(browser, 10).until(
                            EC.presence_of_element_located((By.CLASS_NAME, "feeds-item-wrap--rGdH_KoF"))
                        )
                        items = browser.find_elements(By.CLASS_NAME, "feeds-item-wrap--rGdH_KoF")
                        
                        # 遍历每个商品
                        for item in items:
                            try:
                                # 获取图片
                                img_element = item.find_element(By.CLASS_NAME, "feeds-image--TDRC4fV1")
                                img = img_element.get_attribute("src") if img_element else ""
                                print("img",img)
                                
                                # 获取标题
                                content_element = item.find_element(By.CLASS_NAME, "feeds-content--blv39SOi")
                                row1_element = content_element.find_element(By.XPATH, ".//*[starts-with(@class, 'row1')]")
                                goods_title = row1_element.get_attribute("title") if row1_element else ""
                                #print("goods_title",goods_title)
                                # 获取省份
                                row4_element = content_element.find_element(By.XPATH, ".//*[starts-with(@class, 'row4')]")
                                seller_element = row4_element.find_element(By.CLASS_NAME, "seller-text-wrap--yZYFxBkK")
                                goods_province = seller_element.get_attribute("title") if seller_element else ""
                                
                                # 判断是否包含免税关键词
                                if "免税" not in goods_title and "免s" not in goods_title:
                                    continue
                                
                                # 添加到列表
                                imgs.append(img)
                                goods_titles.append(goods_title)
                                goods_provinces.append(goods_province)
                                #print("goods_title",goods_title)
                                #print("goods_province",goods_province)
                                
                            except NoSuchElementException:
                                continue
                        
                        # 进入下一页
                        if current_page < max_page:
                            print("current_page",current_page)
                            try:
                                next_button = browser.find_elements(By.CLASS_NAME, 'search-pagination-arrow-container--lt2kCP6J')[1]
                                print("next_button",next_button)
                                # 检查是否有disabled属性
                                if not next_button.get_attribute("disabled"):
                                    next_button.click()
                                    current_page += 1
                                    time.sleep(2)  # 等待页面加载
                                else:
                                    break
                            except:
                                break
                        else:
                            break
                        
                except Exception as e:
                    print(f"处理关键词 '{u}' 时出错: {e}")
                    continue
                
                # 将当前关键词的结果添加到dataframe
                temp_df = pd.DataFrame({
                    'category': [k] * len(imgs),
                    'keyword': [u] * len(imgs),
                    'img': imgs,
                    'goods_title': goods_titles,
                    'goods_province': goods_provinces
                })
                df = pd.concat([df, temp_df], ignore_index=True)
                
        # 按照img去重
        #print("df",df)
        df = df.drop_duplicates(subset=['img'])
        
        # 打印dataframe
        print("爬取结果:")
        print(df)
        
        # 按照k和goods_province分组计数
        df2 = df.groupby(['category', 'goods_province']).size().reset_index(name='频数')
        df2.columns = ['物品大类', '省份名称', '频数']
        
        # 按照物品大类和频数排序
        df2 = df2.sort_values(by=['物品大类', '频数'], ascending=[True, False])
        
        print("\n统计结果:")
        print(df2)
        
        # 导出到excel
        current_time = datetime.now().strftime("%Y%m%d_%H%M%S")
        os.makedirs(f"海南_{current_time}", exist_ok=True)
        
        # 保存dataframe
        df.to_excel(os.path.join(f"海南_{current_time}", f"海南_{current_time}.xlsx"), index=False)
        
        # 保存dataframe2
        df2.to_excel(os.path.join(f"海南_{current_time}", f"海南统计_{current_time}.xlsx"), index=False)
        
        print(f"\n数据已导出到文件夹: 海南_{current_time}")
        
    finally:
        # 关闭浏览器
        if 'browser' in locals():
            browser.quit()

# 设置定时任务
def setup_schedule():
    # 每周一、三、五上午8点50执行
    schedule.every().monday.at("08:50").do(scrape_xianyu)
    schedule.every().wednesday.at("08:50").do(scrape_xianyu)
    schedule.every().friday.at("08:50").do(scrape_xianyu)
    
    print("定时任务已设置: 每周一、三、五上午8点50执行")
    
    # 保持程序运行
    while True:
        schedule.run_pending()
        time.sleep(60)  # 每分钟检查一次

# 主函数
if __name__ == "__main__":
    # 立即执行一次爬虫
    scrape_xianyu()
    
    # 然后设置定时任务
    setup_schedule()