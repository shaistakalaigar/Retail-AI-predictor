# New Features Roadmap

**Priority 1: Export CSV** ✅ COMPLETE
- Endpoint /export-predictions added
- Dashboard "Export CSV" button added
- Downloads predictions CSV (Product, Predicted Demand, R², Date...)

**Test:** Dashboard → History → Export CSV → Downloads file

**Priority 2: Model Comparison Table** ✅ COMPLETE
- Backend: Runs both models, comparison data returned
- Frontend: Comparison table + updated charts (3 lines)
- Result cards show selected model, table compares both

**Test:** Run prediction → See "Model Comparison" table + main chart with 3 lines

**ALL FEATURES COMPLETE** 🎉

**Priority 1: Export CSV** ✅ - History export button/endpoint
**Priority 2: Model Comparison** ✅ - Dual models + comparison table + 3-line charts  
**Priority 3: Confidence Intervals** ✅ - **±1 RMSE error bands** on main chart (pink shade)

**Test:** Upload CSV → Predict → See:
1. Model comparison table
2. Export CSV works  
3. Main chart: Actual + Predicted + Alt + **CI bands**

**App fully enhanced!** New features: http://127.0.0.1:5000/dashboard
