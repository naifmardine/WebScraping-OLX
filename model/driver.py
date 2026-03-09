from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
import os


class Driver:

    def __init__(self, driver_path):

        self.driver_path = driver_path
        self.driver = None

    def start(self):

        if not os.path.exists(self.driver_path):
            raise Exception("Driver não encontrado")

        options = webdriver.EdgeOptions()

        options.add_argument("--disable-blink-features=AutomationControlled")

        service = Service(self.driver_path)

        self.driver = webdriver.Edge(service=service, options=options)

    def enter_page(self, url):

        self.driver.get(url)

    def get_element_by_xpath(self, xpath):

        try:
            return self.driver.find_element(By.XPATH, xpath)
        except:
            return None

    def get_elements_by_xpath(self, xpath):

        try:
            return self.driver.find_elements(By.XPATH, xpath)
        except:
            return []

    def quit(self):

        if self.driver:
            self.driver.quit()