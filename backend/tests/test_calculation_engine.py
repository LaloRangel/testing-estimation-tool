"""
Unit Tests for Calculation Engine
Tests for all calculation formulas and business logic
"""

import pytest
from app.services.calculation_engine import CalculationEngine


class TestDesignEffortCalculation:
    """Tests for design effort calculation"""
    
    def test_calculate_design_effort_basic(self):
        """Test basic design effort calculation"""
        tc_by_complexity = {
            'low': 10,
            'medium': 5,
            'high': 3,
            'very_high': 1
        }
        design_params = {
            'low': 0.5,
            'medium': 1.0,
            'high': 2.0,
            'very_high': 4.0
        }
        
        result = CalculationEngine.calculate_design_effort(
            tc_by_complexity,
            design_params
        )
        
        assert result['low'] == 5.0  # 10 * 0.5
        assert result['medium'] == 5.0  # 5 * 1.0
        assert result['high'] == 6.0  # 3 * 2.0
        assert result['very_high'] == 4.0  # 1 * 4.0
        assert result['total'] == 20.0
    
    def test_calculate_design_effort_zero_cases(self):
        """Test design effort with zero test cases"""
        tc_by_complexity = {
            'low': 0,
            'medium': 0,
            'high': 0,
            'very_high': 0
        }
        design_params = {
            'low': 0.5,
            'medium': 1.0,
            'high': 2.0,
            'very_high': 4.0
        }
        
        result = CalculationEngine.calculate_design_effort(
            tc_by_complexity,
            design_params
        )
        
        assert result['total'] == 0.0


class TestExecutionEffortCalculation:
    """Tests for execution effort calculation"""
    
    def test_calculate_execution_effort_basic(self):
        """Test basic execution effort calculation"""
        tc_by_complexity = {
            'low': 20,
            'medium': 15,
            'high': 5,
            'very_high': 2
        }
        execution_params = {
            'low': 0.25,
            'medium': 0.5,
            'high': 1.0,
            'very_high': 2.0
        }
        
        result = CalculationEngine.calculate_execution_effort(
            tc_by_complexity,
            execution_params
        )
        
        assert result['low'] == 5.0  # 20 * 0.25
        assert result['medium'] == 7.5  # 15 * 0.5
        assert result['high'] == 5.0  # 5 * 1.0
        assert result['very_high'] == 4.0  # 2 * 2.0
        assert result['total'] == 21.5


class TestDataCreationEffortCalculation:
    """Tests for data creation effort calculation"""
    
    def test_calculate_data_creation_effort(self):
        """Test data creation effort calculation"""
        data_by_complexity = {
            'low': 5,
            'medium': 3,
            'high': 2,
            'very_high': 1
        }
        data_params = {
            'low': 0.5,
            'medium': 1.0,
            'high': 2.0,
            'very_high': 4.0
        }
        
        result = CalculationEngine.calculate_data_creation_effort(
            data_by_complexity,
            data_params
        )
        
        assert result['low'] == 2.5  # 5 * 0.5
        assert result['medium'] == 3.0  # 3 * 1.0
        assert result['high'] == 4.0  # 2 * 2.0
        assert result['very_high'] == 4.0  # 1 * 4.0
        assert result['total'] == 13.5


class TestWeightedAverageCalculation:
    """Tests for weighted average execution calculation"""
    
    def test_calculate_weighted_average_basic(self):
        """Test weighted average calculation"""
        tc_by_complexity = {
            'low': 20,
            'medium': 15,
            'high': 5,
            'very_high': 2
        }
        execution_params = {
            'low': 0.25,
            'medium': 0.5,
            'high': 1.0,
            'very_high': 2.0
        }
        
        # Total weighted: (20*0.25) + (15*0.5) + (5*1.0) + (2*2.0) = 21.5
        # Total TC: 42
        # Average: 21.5 / 42 = 0.5119
        
        result = CalculationEngine.calculate_weighted_average_execution(
            tc_by_complexity,
            execution_params
        )
        
        assert result == pytest.approx(0.5119, rel=1e-3)
    
    def test_calculate_weighted_average_zero_cases(self):
        """Test weighted average with zero test cases"""
        tc_by_complexity = {
            'low': 0,
            'medium': 0,
            'high': 0,
            'very_high': 0
        }
        execution_params = {
            'low': 0.25,
            'medium': 0.5,
            'high': 1.0,
            'very_high': 2.0
        }
        
        result = CalculationEngine.calculate_weighted_average_execution(
            tc_by_complexity,
            execution_params
        )
        
        assert result == 0.0
    
    def test_calculate_weighted_average_single_complexity(self):
        """Test weighted average with single complexity"""
        tc_by_complexity = {
            'low': 0,
            'medium': 10,
            'high': 0,
            'very_high': 0
        }
        execution_params = {
            'low': 0.25,
            'medium': 0.5,
            'high': 1.0,
            'very_high': 2.0
        }
        
        result = CalculationEngine.calculate_weighted_average_execution(
            tc_by_complexity,
            execution_params
        )
        
        assert result == 0.5  # All medium complexity


class TestRegressionCalculation:
    """Tests for regression effort calculation"""
    
    def test_calculate_regression_effort(self):
        """Test regression effort calculation"""
        total_tc = 40
        regression_percentage = 25.0
        weighted_avg = 0.5
        
        result = CalculationEngine.calculate_regression_effort(
            total_tc,
            regression_percentage,
            weighted_avg
        )
        
        assert result['test_cases'] == 10.0  # 40 * 0.25
        assert result['hours'] == 5.0  # 10 * 0.5
    
    def test_calculate_regression_effort_zero_percentage(self):
        """Test regression with zero percentage"""
        result = CalculationEngine.calculate_regression_effort(
            40, 0.0, 0.5
        )
        
        assert result['test_cases'] == 0.0
        assert result['hours'] == 0.0


class TestRetestCalculation:
    """Tests for retest effort calculation"""
    
    def test_calculate_retest_effort(self):
        """Test retest effort calculation"""
        total_tc = 40
        retest_percentage = 15.0
        weighted_avg = 0.5
        
        result = CalculationEngine.calculate_retest_effort(
            total_tc,
            retest_percentage,
            weighted_avg
        )
        
        assert result['test_cases'] == 6.0  # 40 * 0.15
        assert result['hours'] == 3.0  # 6 * 0.5


class TestActivitiesCalculation:
    """Tests for activities effort calculation"""
    
    def test_calculate_activities_effort(self):
        """Test activities effort calculation"""
        activities_minutes = [120, 180, 240, 60]
        
        result = CalculationEngine.calculate_activities_effort(
            activities_minutes
        )
        
        # Total: 600 minutes = 10 hours
        assert result == 10.0
    
    def test_calculate_activities_effort_empty(self):
        """Test activities with empty list"""
        result = CalculationEngine.calculate_activities_effort([])
        assert result == 0.0


class TestUATSupportCalculation:
    """Tests for UAT support effort calculation"""
    
    def test_calculate_uat_support_effort(self):
        """Test UAT support effort calculation"""
        total_execution = 20.0
        uat_percentage = 10.0
        
        result = CalculationEngine.calculate_uat_support_effort(
            total_execution,
            uat_percentage
        )
        
        assert result == 2.0  # 20 * 0.10


class TestTotalTestCasesCalculation:
    """Tests for total test cases calculation"""
    
    def test_calculate_total_test_cases(self):
        """Test total test cases across functionalities"""
        functionalities = [
            {
                'test_cases_low': 10,
                'test_cases_medium': 5,
                'test_cases_high': 3,
                'test_cases_very_high': 1
            },
            {
                'test_cases_low': 8,
                'test_cases_medium': 6,
                'test_cases_high': 4,
                'test_cases_very_high': 2
            }
        ]
        
        result = CalculationEngine.calculate_total_test_cases(
            functionalities
        )
        
        assert result['low'] == 18
        assert result['medium'] == 11
        assert result['high'] == 7
        assert result['very_high'] == 3
        assert result['total'] == 39


class TestCompleteEstimation:
    """Tests for complete estimation calculation"""
    
    def test_calculate_complete_estimation(self):
        """Test complete estimation with all components"""
        functionalities = [
            {
                'test_cases_low': 10,
                'test_cases_medium': 5,
                'test_cases_high': 3,
                'test_cases_very_high': 1
            }
        ]
        
        data_by_complexity = {
            'low': 5,
            'medium': 3,
            'high': 2,
            'very_high': 1
        }
        
        design_params = {
            'low': 0.5,
            'medium': 1.0,
            'high': 2.0,
            'very_high': 4.0
        }
        
        execution_params = {
            'low': 0.25,
            'medium': 0.5,
            'high': 1.0,
            'very_high': 2.0
        }
        
        data_params = {
            'low': 0.5,
            'medium': 1.0,
            'high': 2.0,
            'very_high': 4.0
        }
        
        result = CalculationEngine.calculate_complete_estimation(
            functionalities=functionalities,
            data_by_complexity=data_by_complexity,
            regression_percentage=20.0,
            retest_percentage=15.0,
            uat_support_percentage=10.0,
            activities_minutes=[120, 180],
            design_parameters=design_params,
            execution_parameters=execution_params,
            data_parameters=data_params
        )
        
        # Verify structure
        assert 'test_cases' in result
        assert 'effort' in result
        assert 'calculations' in result
        
        # Verify test cases
        assert result['test_cases']['total'] == 19
        assert result['test_cases']['by_complexity']['low'] == 10
        
        # Verify effort components exist
        assert 'design' in result['effort']
        assert 'execution' in result['effort']
        assert 'data_creation' in result['effort']
        assert 'regression' in result['effort']
        assert 'retest' in result['effort']
        assert 'uat_support' in result['effort']
        assert 'activities' in result['effort']
        assert 'total' in result['effort']
        
        # Verify total is sum of components
        total = (
            result['effort']['design']['total'] +
            result['effort']['execution']['total'] +
            result['effort']['data_creation']['total'] +
            result['effort']['regression'] +
            result['effort']['retest'] +
            result['effort']['uat_support'] +
            result['effort']['activities']
        )
        assert result['effort']['total'] == pytest.approx(total, rel=1e-2)


class TestValidations:
    """Tests for validation methods"""
    
    def test_validate_percentages_valid(self):
        """Test percentage validation with valid values"""
        assert CalculationEngine.validate_percentages(20.0, 15.0, 10.0) is True
        assert CalculationEngine.validate_percentages(0.0, 0.0, 0.0) is True
        assert CalculationEngine.validate_percentages(100.0, 100.0, 100.0) is True
    
    def test_validate_percentages_invalid(self):
        """Test percentage validation with invalid values"""
        assert CalculationEngine.validate_percentages(-1.0, 15.0) is False
        assert CalculationEngine.validate_percentages(20.0, 101.0) is False
        assert CalculationEngine.validate_percentages(20.0, 15.0, -5.0) is False
    
    def test_validate_test_cases_valid(self):
        """Test test cases validation with valid values"""
        tc = {'low': 10, 'medium': 5, 'high': 3, 'very_high': 1}
        assert CalculationEngine.validate_test_cases(tc) is True
        
        tc_zero = {'low': 0, 'medium': 0, 'high': 0, 'very_high': 0}
        assert CalculationEngine.validate_test_cases(tc_zero) is True
    
    def test_validate_test_cases_invalid(self):
        """Test test cases validation with invalid values"""
        tc = {'low': -1, 'medium': 5, 'high': 3, 'very_high': 1}
        assert CalculationEngine.validate_test_cases(tc) is False


class TestEdgeCases:
    """Tests for edge cases and boundary conditions"""
    
    def test_very_large_numbers(self):
        """Test calculation with very large numbers"""
        tc_by_complexity = {
            'low': 10000,
            'medium': 5000,
            'high': 1000,
            'very_high': 100
        }
        execution_params = {
            'low': 0.25,
            'medium': 0.5,
            'high': 1.0,
            'very_high': 2.0
        }
        
        result = CalculationEngine.calculate_execution_effort(
            tc_by_complexity,
            execution_params
        )
        
        assert result['total'] > 0
        assert isinstance(result['total'], float)
    
    def test_decimal_precision(self):
        """Test that calculations maintain proper decimal precision"""
        tc_by_complexity = {
            'low': 3,
            'medium': 0,
            'high': 0,
            'very_high': 0
        }
        execution_params = {
            'low': 0.333333,
            'medium': 0.0,
            'high': 0.0,
            'very_high': 0.0
        }
        
        result = CalculationEngine.calculate_execution_effort(
            tc_by_complexity,
            execution_params
        )
        
        # Should round to 2 decimal places
        assert result['low'] == 1.0  # 3 * 0.333333 = 0.999999 ≈ 1.00

# Made with Bob
