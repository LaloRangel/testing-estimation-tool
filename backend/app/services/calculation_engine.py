"""
Calculation Engine Service
Core business logic for test estimation calculations

This service implements all the calculation formulas defined in the SRS:
- Test case effort by complexity
- Weighted average for regression/retest
- Additional activities effort
- Total estimation calculation
"""

from typing import Dict, List, Optional
from decimal import Decimal, ROUND_HALF_UP


class CalculationEngine:
    """
    Calculation engine for test estimation
    
    Implements all business rules and formulas for calculating
    test effort based on parameters, test cases, and activities.
    """
    
    @staticmethod
    def calculate_design_effort(
        test_cases_by_complexity: Dict[str, int],
        design_parameters: Dict[str, float]
    ) -> Dict[str, float]:
        """
        Calculate design effort for test cases
        
        Formula: TC_per_complexity × Design_Hours_per_complexity
        
        Args:
            test_cases_by_complexity: Dict with keys: low, medium, high, very_high
            design_parameters: Dict with keys: low, medium, high, very_high
            
        Returns:
            Dict with effort hours per complexity and total
        """
        effort = {}
        total = 0.0
        
        for complexity in ['low', 'medium', 'high', 'very_high']:
            tc_count = test_cases_by_complexity.get(complexity, 0)
            param_hours = design_parameters.get(complexity, 0.0)
            
            effort_hours = tc_count * param_hours
            effort[complexity] = round(effort_hours, 2)
            total += effort_hours
        
        effort['total'] = round(total, 2)
        return effort
    
    @staticmethod
    def calculate_execution_effort(
        test_cases_by_complexity: Dict[str, int],
        execution_parameters: Dict[str, float]
    ) -> Dict[str, float]:
        """
        Calculate execution effort for test cases
        
        Formula: TC_per_complexity × Execution_Hours_per_complexity
        
        Args:
            test_cases_by_complexity: Dict with keys: low, medium, high, very_high
            execution_parameters: Dict with keys: low, medium, high, very_high
            
        Returns:
            Dict with effort hours per complexity and total
        """
        effort = {}
        total = 0.0
        
        for complexity in ['low', 'medium', 'high', 'very_high']:
            tc_count = test_cases_by_complexity.get(complexity, 0)
            param_hours = execution_parameters.get(complexity, 0.0)
            
            effort_hours = tc_count * param_hours
            effort[complexity] = round(effort_hours, 2)
            total += effort_hours
        
        effort['total'] = round(total, 2)
        return effort
    
    @staticmethod
    def calculate_data_creation_effort(
        data_by_complexity: Dict[str, int],
        data_parameters: Dict[str, float]
    ) -> Dict[str, float]:
        """
        Calculate effort for test data creation
        
        Formula: Data_per_complexity × Data_Hours_per_complexity
        
        Args:
            data_by_complexity: Dict with keys: low, medium, high, very_high
            data_parameters: Dict with keys: low, medium, high, very_high
            
        Returns:
            Dict with effort hours per complexity and total
        """
        effort = {}
        total = 0.0
        
        for complexity in ['low', 'medium', 'high', 'very_high']:
            data_count = data_by_complexity.get(complexity, 0)
            param_hours = data_parameters.get(complexity, 0.0)
            
            effort_hours = data_count * param_hours
            effort[complexity] = round(effort_hours, 2)
            total += effort_hours
        
        effort['total'] = round(total, 2)
        return effort
    
    @staticmethod
    def calculate_weighted_average_execution(
        test_cases_by_complexity: Dict[str, int],
        execution_parameters: Dict[str, float]
    ) -> float:
        """
        Calculate weighted average of execution effort
        
        This is used for regression and retest calculations.
        
        Formula: Σ(TC_per_complexity × Execution_Hours_per_complexity) / Total_TC
        
        Args:
            test_cases_by_complexity: Dict with keys: low, medium, high, very_high
            execution_parameters: Dict with keys: low, medium, high, very_high
            
        Returns:
            Weighted average hours per test case
        """
        total_weighted_hours = 0.0
        total_test_cases = 0
        
        for complexity in ['low', 'medium', 'high', 'very_high']:
            tc_count = test_cases_by_complexity.get(complexity, 0)
            param_hours = execution_parameters.get(complexity, 0.0)
            
            total_weighted_hours += tc_count * param_hours
            total_test_cases += tc_count
        
        if total_test_cases == 0:
            return 0.0
        
        weighted_average = total_weighted_hours / total_test_cases
        return round(weighted_average, 4)  # More precision for intermediate calculation
    
    @staticmethod
    def calculate_regression_effort(
        total_test_cases: int,
        regression_percentage: float,
        weighted_average_execution: float
    ) -> Dict[str, float]:
        """
        Calculate regression testing effort
        
        Formulas:
        - TC_regression = Total_TC × (regression_percentage / 100)
        - Hours_regression = TC_regression × Weighted_Average_Execution
        
        Args:
            total_test_cases: Total number of test cases
            regression_percentage: Percentage of test cases for regression (0-100)
            weighted_average_execution: Weighted average execution hours per TC
            
        Returns:
            Dict with test_cases and hours for regression
        """
        tc_regression = total_test_cases * (regression_percentage / 100.0)
        hours_regression = tc_regression * weighted_average_execution
        
        return {
            'test_cases': round(tc_regression, 2),
            'hours': round(hours_regression, 2)
        }
    
    @staticmethod
    def calculate_retest_effort(
        total_test_cases: int,
        retest_percentage: float,
        weighted_average_execution: float
    ) -> Dict[str, float]:
        """
        Calculate retest effort
        
        Formulas:
        - TC_retest = Total_TC × (retest_percentage / 100)
        - Hours_retest = TC_retest × Weighted_Average_Execution
        
        Args:
            total_test_cases: Total number of test cases
            retest_percentage: Percentage of test cases for retest (0-100)
            weighted_average_execution: Weighted average execution hours per TC
            
        Returns:
            Dict with test_cases and hours for retest
        """
        tc_retest = total_test_cases * (retest_percentage / 100.0)
        hours_retest = tc_retest * weighted_average_execution
        
        return {
            'test_cases': round(tc_retest, 2),
            'hours': round(hours_retest, 2)
        }
    
    @staticmethod
    def calculate_activities_effort(
        activities_minutes: List[int]
    ) -> float:
        """
        Calculate total effort for additional activities
        
        Formula: Σ(minutes) / 60
        
        Args:
            activities_minutes: List of minutes for each activity
            
        Returns:
            Total hours for activities
        """
        total_minutes = sum(activities_minutes)
        total_hours = total_minutes / 60.0
        return round(total_hours, 2)
    
    @staticmethod
    def calculate_uat_support_effort(
        total_execution_hours: float,
        uat_support_percentage: float
    ) -> float:
        """
        Calculate UAT support effort
        
        Formula: Total_Execution_Hours × (uat_support_percentage / 100)
        
        Args:
            total_execution_hours: Total execution hours
            uat_support_percentage: Percentage for UAT support (0-100)
            
        Returns:
            Hours for UAT support
        """
        uat_hours = total_execution_hours * (uat_support_percentage / 100.0)
        return round(uat_hours, 2)
    
    @staticmethod
    def calculate_total_test_cases(
        functionalities: List[Dict[str, int]]
    ) -> Dict[str, int]:
        """
        Calculate total test cases across all functionalities
        
        Args:
            functionalities: List of dicts with test cases by complexity
            
        Returns:
            Dict with total test cases by complexity and grand total
        """
        totals = {
            'low': 0,
            'medium': 0,
            'high': 0,
            'very_high': 0
        }
        
        for functionality in functionalities:
            totals['low'] += functionality.get('test_cases_low', 0)
            totals['medium'] += functionality.get('test_cases_medium', 0)
            totals['high'] += functionality.get('test_cases_high', 0)
            totals['very_high'] += functionality.get('test_cases_very_high', 0)
        
        totals['total'] = sum([
            totals['low'],
            totals['medium'],
            totals['high'],
            totals['very_high']
        ])
        
        return totals
    
    @classmethod
    def calculate_complete_estimation(
        cls,
        functionalities: List[Dict[str, int]],
        data_by_complexity: Dict[str, int],
        regression_percentage: float,
        retest_percentage: float,
        uat_support_percentage: float,
        activities_minutes: List[int],
        design_parameters: Dict[str, float],
        execution_parameters: Dict[str, float],
        data_parameters: Dict[str, float]
    ) -> Dict:
        """
        Calculate complete estimation with all components
        
        This is the main calculation method that orchestrates all
        individual calculations to produce the final estimation.
        
        Args:
            functionalities: List of functionalities with test cases
            data_by_complexity: Test data counts by complexity
            regression_percentage: Regression percentage (0-100)
            retest_percentage: Retest percentage (0-100)
            uat_support_percentage: UAT support percentage (0-100)
            activities_minutes: List of minutes for activities
            design_parameters: Design effort parameters
            execution_parameters: Execution effort parameters
            data_parameters: Data creation effort parameters
            
        Returns:
            Complete estimation breakdown with all calculations
        """
        # Calculate total test cases
        tc_totals = cls.calculate_total_test_cases(functionalities)
        tc_by_complexity = {
            'low': tc_totals['low'],
            'medium': tc_totals['medium'],
            'high': tc_totals['high'],
            'very_high': tc_totals['very_high']
        }
        total_tc = tc_totals['total']
        
        # Calculate design effort
        design_effort = cls.calculate_design_effort(
            tc_by_complexity,
            design_parameters
        )
        
        # Calculate execution effort
        execution_effort = cls.calculate_execution_effort(
            tc_by_complexity,
            execution_parameters
        )
        
        # Calculate data creation effort
        data_effort = cls.calculate_data_creation_effort(
            data_by_complexity,
            data_parameters
        )
        
        # Calculate weighted average for regression/retest
        weighted_avg = cls.calculate_weighted_average_execution(
            tc_by_complexity,
            execution_parameters
        )
        
        # Calculate regression effort
        regression = cls.calculate_regression_effort(
            total_tc,
            regression_percentage,
            weighted_avg
        )
        
        # Calculate retest effort
        retest = cls.calculate_retest_effort(
            total_tc,
            retest_percentage,
            weighted_avg
        )
        
        # Calculate UAT support effort
        uat_support = cls.calculate_uat_support_effort(
            execution_effort['total'],
            uat_support_percentage
        )
        
        # Calculate activities effort
        activities_hours = cls.calculate_activities_effort(activities_minutes)
        
        # Calculate total hours
        total_hours = (
            design_effort['total'] +
            execution_effort['total'] +
            data_effort['total'] +
            regression['hours'] +
            retest['hours'] +
            uat_support +
            activities_hours
        )
        
        # Build complete result
        result = {
            'test_cases': {
                'by_complexity': tc_by_complexity,
                'total': total_tc,
                'regression': regression['test_cases'],
                'retest': retest['test_cases']
            },
            'effort': {
                'design': design_effort,
                'execution': execution_effort,
                'data_creation': data_effort,
                'regression': regression['hours'],
                'retest': retest['hours'],
                'uat_support': uat_support,
                'activities': activities_hours,
                'total': round(total_hours, 2)
            },
            'calculations': {
                'weighted_average_execution': weighted_avg,
                'regression_percentage': regression_percentage,
                'retest_percentage': retest_percentage,
                'uat_support_percentage': uat_support_percentage
            }
        }
        
        return result
    
    @staticmethod
    def validate_percentages(
        regression_percentage: float,
        retest_percentage: float,
        uat_support_percentage: Optional[float] = None
    ) -> bool:
        """
        Validate that percentages are within valid range
        
        Args:
            regression_percentage: Regression percentage
            retest_percentage: Retest percentage
            uat_support_percentage: UAT support percentage (optional)
            
        Returns:
            True if all percentages are valid (0-100)
        """
        percentages = [regression_percentage, retest_percentage]
        if uat_support_percentage is not None:
            percentages.append(uat_support_percentage)
        
        return all(0 <= p <= 100 for p in percentages)
    
    @staticmethod
    def validate_test_cases(
        test_cases_by_complexity: Dict[str, int]
    ) -> bool:
        """
        Validate that test case counts are non-negative
        
        Args:
            test_cases_by_complexity: Dict with test case counts
            
        Returns:
            True if all counts are non-negative
        """
        return all(
            count >= 0 
            for count in test_cases_by_complexity.values()
        )

# Made with Bob
