import numpy as np
import logging
from datetime import datetime
import pandas as pd

# ВКЛЮЧИ ДЕМО-РЕЖИМ, ЧТОБЫ НЕ ВВОДИТЬ ДАННЫЕ ВРУЧНУЮ
DEMO_MODE = True 

def setup_logger():
    logger = logging.getLogger('AHP_Method')
    logger.setLevel(logging.DEBUG)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    file_handler = logging.FileHandler(f'ahp_log_{timestamp}.log', encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    return logger

class AHPMethod:
    RI = {1: 0, 2: 0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}
    
    def __init__(self, logger):
        self.logger = logger
        self.criteria = []
        self.alternatives = []
        self.criteria_matrix = None
        self.alternative_matrices = {}
        self.criteria_weights = None
        self.alternative_priorities = None
        
    def create_pairwise_matrix(self, size, name=""):
        if DEMO_MODE:
            self.logger.info(f"Демо-режим: генерация матрицы {name}")
            # В демо-режиме создаем простую согласованную матрицу для теста
            matrix = np.ones((size, size))
            for i in range(size):
                for j in range(i + 1, size):
                    val = np.random.choice([1, 2, 3, 4, 5])
                    matrix[i, j] = val
                    matrix[j, i] = 1.0 / val
            return matrix

        self.logger.info(f"Создание матрицы парных сравнений {name} размером {size}x{size}")
        matrix = np.ones((size, size))
        print(f"\nЗаполнение матрицы: {name}")
        print("Шкала Саати: 1-равная, 3-умеренное, 5-существенное, 7-значительное, 9-очень сильное\n")
        
        for i in range(size):
            for j in range(i + 1, size):
                while True:
                    try:
                        val = float(input(f"Насколько элемент {i+1} важнее элемента {j+1}? (1-9): "))
                        if 1 <= val <= 9: break
                        print("Значение должно быть от 1 до 9")
                    except ValueError:
                        print("Введите корректное число")
                matrix[i, j] = val
                matrix[j, i] = 1.0 / val
        return matrix
    
    def calculate_priority_vector(self, matrix):
        n = matrix.shape[0]
        product = np.prod(matrix, axis=1)
        geometric_mean = np.power(product, 1/n)
        return geometric_mean / np.sum(geometric_mean)
    
    def check_consistency(self, matrix, priorities):
        n = matrix.shape[0]
        weighted_sum = np.dot(matrix, priorities)
        lambda_max = np.sum(weighted_sum / priorities) / n
        CI = (lambda_max - n) / (n - 1) if n > 1 else 0
        RI = self.RI.get(n, 1.49)
        CR = CI / RI if RI > 0 else 0
        is_consistent = CR < 0.1
        return {'lambda_max': lambda_max, 'CI': CI, 'CR': CR, 'is_consistent': is_consistent}
    
    def input_data(self):
        if DEMO_MODE:
            self.logger.info("Демо-режим: загрузка тестовых данных")
            self.criteria = ['Стоимость', 'Престиж', 'Локация', 'Качество', 'Карьера']
            self.alternatives = ['МГУ', 'ВШЭ', 'МФТИ']
            return 5, 3

        while True:
            try:
                n_criteria = int(input("\nВведите количество критериев (не менее 5): "))
                if n_criteria >= 5: break
                print("Критериев должно быть не менее 5")
            except ValueError: print("Введите корректное число")
            
        while True:
            try:
                n_alternatives = int(input("Введите количество альтернатив (не менее 3): "))
                if n_alternatives >= 3: break
                print("Альтернатив должно быть не менее 3")
            except ValueError: print("Введите корректное число")
            
        print(f"\nВведите названия {n_criteria} критериев:")
        self.criteria = [input(f"Критерий {i+1}: ").strip() or f"Критерий {i+1}" for i in range(n_criteria)]
        
        print(f"\nВведите названия {n_alternatives} альтернатив:")
        self.alternatives = [input(f"Университет {i+1}: ").strip() or f"Университет {i+1}" for i in range(n_alternatives)]
        
        return n_criteria, n_alternatives
    
    def run(self):
        self.logger.info("ЗАПУСК МЕТОДА АНАЛИЗА ИЕРАРХИЙ (AHP) - ВЫБОР УНИВЕРСИТЕТА")
        n_criteria, n_alternatives = self.input_data()
        
        print("\n" + "="*60)
        print("ШАГ 1: Сравнение критериев")
        print("="*60)
        self.criteria_matrix = self.create_pairwise_matrix(n_criteria, "Критерии")
        self.criteria_weights = self.calculate_priority_vector(self.criteria_matrix)
        criteria_consistency = self.check_consistency(self.criteria_matrix, self.criteria_weights)
        
        print("\nВеса критериев:")
        for crit, weight in zip(self.criteria, self.criteria_weights):
            print(f"  {crit}: {weight:.4f}")
        
        print("\n" + "="*60)
        print("ШАГ 2: Сравнение альтернатив по каждому критерию")
        print("="*60)
        self.alternative_priorities = np.zeros((n_alternatives, n_criteria))
        
        for k, criterion in enumerate(self.criteria):
            print(f"\n--- Критерий: {criterion} ---")
            matrix = self.create_pairwise_matrix(n_alternatives, f"Альтернативы по '{criterion}'")
            self.alternative_matrices[criterion] = matrix
            priorities = self.calculate_priority_vector(matrix)
            self.alternative_priorities[:, k] = priorities
            
            print(f"Приоритеты альтернатив по '{criterion}':")
            for alt, priority in zip(self.alternatives, priorities):
                print(f"  {alt}: {priority:.4f}")
        
        print("\n" + "="*60)
        print("ШАГ 3: Расчет итоговых приоритетов")
        print("="*60)
        final_priorities = np.dot(self.alternative_priorities, self.criteria_weights)
        sorted_indices = np.argsort(final_priorities)[::-1]
        
        print("\n📊 ИТОГОВЫЕ РЕЗУЛЬТАТЫ:")
        print(f"{'Место':<6}{'Университет':<20}{'Приоритет':<10}{'Рекомендация'}")
        print("-"*50)
        for rank, idx in enumerate(sorted_indices, 1):
            alt = self.alternatives[idx]
            priority = final_priorities[idx]
            rec = "✓ РЕКОМЕНДУЕТСЯ" if rank == 1 else ""
            print(f"{rank:<6}{alt:<20}{priority:<10.4f}{rec}")
        
        print("\n📋 ОТЧЕТ О СОГЛАСОВАННОСТИ:")
        all_consistent = criteria_consistency['is_consistent']
        print(f"Матрица критериев: CR = {criteria_consistency['CR']:.4f} - {'✓ Согласована' if criteria_consistency['is_consistent'] else '✗ НЕ согласована'}")
        
        for criterion, matrix in self.alternative_matrices.items():
            priorities = self.alternative_priorities[:, self.criteria.index(criterion)]
            consistency = self.check_consistency(matrix, priorities)
            all_consistent = all_consistent and consistency['is_consistent']
            print(f"Матрица '{criterion}': CR = {consistency['CR']:.4f} - {'✓ Согласована' if consistency['is_consistent'] else '✗ НЕ согласована'}")
        
        if all_consistent: print("\n✓ Все матрицы согласованы! Результаты надежны.")
        else: print("\n⚠ Внимание! Некоторые матрицы не согласованы.")
        
        return {
            'criteria_weights': dict(zip(self.criteria, self.criteria_weights)),
            'final_priorities': dict(zip(self.alternatives, final_priorities)),
            'best_alternative': self.alternatives[sorted_indices[0]],
            'all_consistent': all_consistent
        }

def main():
    logger = setup_logger()
    try:
        ahp = AHPMethod(logger)
        result = ahp.run()
        print(f"\n РЕКОМЕНДУЕМЫЙ УНИВЕРСИТЕТ: {result['best_alternative']}")
    except Exception as e:
        logger.error(f"Ошибка: {str(e)}", exc_info=True)

if __name__ == "__main__":
    main()