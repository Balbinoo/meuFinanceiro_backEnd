from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
)
from django.urls import path, include

from finance.views.api.evolution_views import getAllExpensesByCategory, getAllIncomeExpenses, getAllNetGrowth, getAverageSpendingByCategory, getCalculateAverage,getAverageNetGrowthByAccount

from .views.crud.user_viewsets import UserViewSet, RegisterView
from .views.crud.expense_viewsets import ExpenseViewSet
from .views.crud.income_viewsets import IncomeViewSet
from .views.crud.goal_viewsets import GoalViewSet
from .views.crud.account_viewsets import AccountViewSet
from . views.crud.investment_viewsets import InvestmentViewSet

from .views.api.expense_views import expectedMonthExpenses, expectedFixedExpenses,expectedVariableExpenses,fixedExpenses,expensesByCategory, variableExpenses

from .views.api.income_views import expectedFixedIncomes, expectedMonthIncomes, expectedVariableIncomes, all_investment_types, incomeList, investmentsList, investmentsListByAccount, investmentsListByType, month_total_fixed_variable, total_invested

from .views.api.dashboard_views import user_name, total_balance, total_accounts, monthly_income, monthly_expense, last_monthly_expense, last_monthly_income, last_monthly_expense, last_monthly_income, monthly_summary, expense_categories, recent_transactions, goals

from .views.api.transactions_views import  getIncomeFiltered, getExpenseFiltered, getAllTransactions, get_accounts_list,get_last_five_months,get_all_categories

from .views.api.economy_views import  get_available_balance_filtered, get_invested_balance_filtered, get_total_balance_filtered, get_top_expenses, get_expense_categories_filter

router = DefaultRouter()
router.register("expenses", ExpenseViewSet, basename="expense")
router.register("incomes", IncomeViewSet, basename="income")
router.register("goals", GoalViewSet, basename="goal")
router.register("accounts", AccountViewSet, basename="account")
router.register("users", UserViewSet, basename="user")
router.register("investment", InvestmentViewSet, basename="investment")

urlpatterns = [
    path("",include(router.urls)),

    path("register/", RegisterView.as_view(), name="register"),
    path("token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenObtainPairView.as_view(), name="token_refresh"),

    path("dashboard/total-balance/", total_balance, name="total_balance"),
    path("dashboard/monthly_income/", monthly_income, name="monthly_income"),
    path("dashboard/monthly_expense/", monthly_expense, name="monthly_expense"),
    path("dashboard/monthly_summary/", monthly_summary, name="monthly_summary"),
    path("dashboard/expense_categories/", expense_categories, name="expense_categories"),
    path("dashboard/recent_transactions/",recent_transactions,name="recent_transactions"), 
    path("dashboard/goals/",goals,name="goals"),
    path("dashboard/last_monthly_expense/",last_monthly_expense,name="last_monthly_expense"),
    path("dashboard/last_monthly_income/",last_monthly_income,name="last_monthly_income"),
    path("dashboard/total_accounts/",total_accounts,name="total_accounts"),
    path("dashboard/user_name/",user_name,name="user_name"),

    path("transactions/all/",getAllTransactions,name="AllTransactions"),
    path("transactions/accounts_list/",get_accounts_list,name="accounts_list"),
    path("transactions/last_five_months/", get_last_five_months,name="get_last_five_months"),
    path("transactions/all_categories/", get_all_categories,name="all_categories"),
    path("transactions/income_filtered/",getIncomeFiltered,name="getIncomeFiltered"),
    path("transactions/expense_filtered/",getExpenseFiltered,name="getExpenseFiltered"),

    path("economy/total_balance_filtered/", get_total_balance_filtered, name="total_balance_filtered"),
    path("economy/invested_balance_filtered/", get_invested_balance_filtered, name="invested_balance_filtered"),
    path("economy/available_balance_filtered/", get_available_balance_filtered, name="available_balance_filtered"),
    path("economy/expense_categories/",get_expense_categories_filter, name="get_expense_categories_filter"),
    path("economy/top_expenses/",get_top_expenses, name="get_top_expenses"),

    path("expenses_page/expected_expenses/", expectedMonthExpenses, name="expectedMonthExpenses"),
    path("expenses_page/expected_fixed/",expectedFixedExpenses, name="expectedFixedExpenses"),
    path("expenses_page/expected_variable/",expectedVariableExpenses, name="expectedVariableExpenses"),
    path("expenses_page/fixed_expenses/",fixedExpenses, name="fixedExpenses"),
    path("expenses_page/expenses_by_category/",expensesByCategory, name="expensesByCategory"),
    path("expenses_page/variable_expenses/",variableExpenses, name="variableExpenses"),

    path("income_page/expected_incomes/",expectedMonthIncomes,name="expectedMonthIncomes"),
    path("income_page/expected_fixed/",expectedFixedIncomes,name="expectedFixedIncomes"),
    path("income_page/expected_variable/",expectedVariableIncomes,name="expectedVariableIncomes"),
    path("income_page/income_list/",incomeList,name="incomeList"),
    path("income_page/investments_list/",investmentsList,name="investmentsList"),
    path("income_page/investment_types/",all_investment_types,name="all_investment_types"),
    path("income_page/total_invested/",total_invested,name="total_invested"),
    path("income_page/investments_list_by_type/",investmentsListByType,name="investmentsListByType"),
    path("income_page/investments_list_by_account/",investmentsListByAccount,name="investmentsListByAccount"),
    path("income_page/income_total_fixed_variable/",month_total_fixed_variable,name="month_total_fixed_variable"),
 
    path("evolution_page/all_income_expense/",getAllIncomeExpenses,name="getAllIncomeExpenses"),
    path("evolution_page/all_expenses_category/",getAllExpensesByCategory,name="getAllExpensesByCategory"),
    path("evolution_page/all_account_growth/",getAllNetGrowth,name="getAllNetGrowth"),
    path("evolution_page/calculate_average/",getCalculateAverage,name="getCalculateAverage"),
    path("evolution_page/average_by_category/",getAverageSpendingByCategory,name="getAverageSpendingByCategory"),
    path("evolution_page/average_growth_by_account/",getAverageNetGrowthByAccount,name="getAverageNetGrowthByAccount"),


]
 