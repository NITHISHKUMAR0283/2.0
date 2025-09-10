# LLM Accuracy Verification - Complete Explanation

## How the JSON Verification Works

The JSON test results contain a comprehensive verification system that cross-checks LLM responses against actual database data. Here's exactly how it works:

## 1. **Database Ground Truth Collection**

For each query, we first get the **actual facts** from the database:

```python
# Execute the same SQL query the LLM system uses
sql_query, params = system.parse_natural_language_query("floats near india")
db_results = system.execute_query(sql_query, params)

# Extract ground truth facts
database_facts = {
    "result_count": 7,  # Exactly 7 floats found
    "float_ids": ["2902191", "2902192", "2902194", ...],
    "temperatures": [8.345, 8.322, 8.355, ...],
    "salinities": [34.871, 34.849, 34.873, ...],
    "profile_counts": [2950, 200816, 212923, ...]
}
```

## 2. **LLM Response Analysis**

Then we parse what the LLM actually said using regex patterns:

```python
# Extract numeric claims from LLM response text
llm_claims = {
    "float_count_claims": [7.0],  # LLM said "7 floats" 
    "temperature_claims": [8.34, 8.32],  # LLM mentioned these temps
    "fabricated_numbers": [345898635266192],  # Suspiciously large numbers
    "salinity_claims": [34.87, 34.85]
}
```

## 3. **Cross-Verification Tests**

We run multiple accuracy tests comparing LLM claims vs database facts:

### **Test 1: Float Count Accuracy** ⭐ CRITICAL
```python
# PASS Example:
database_facts["result_count"] = 7
llm_claims["float_count_claims"] = [7.0]
✅ PASS: 7 == 7

# FAIL Example:  
database_facts["result_count"] = 7
llm_claims["float_count_claims"] = [3.0, 5.0]
❌ FAIL: "Claims 3 floats, actual database returned 7 floats"
```

### **Test 2: Fabrication Detection** ⭐ CRITICAL
```python
# PASS Example:
llm_claims["temperature_claims"] = [8.34]  # Realistic ocean temp
✅ PASS: Normal ocean temperature

# FAIL Example:
llm_claims["fabricated_numbers"] = [345898635266192]  # > 10 million
❌ FAIL: "Suspicious large number: 345,898,635,266,192"
```

### **Test 3: Temperature Range Validation**
```python
# PASS Example:
database_facts["temperatures"] = [8.3, 8.4, 8.5]
llm_claims["temperature_claims"] = [8.34]
✅ PASS: 8.34 is within actual range [8.3-8.5]

# FAIL Example:
database_facts["temperatures"] = [8.3, 8.4, 8.5] 
llm_claims["temperature_claims"] = [25.0]
❌ FAIL: "Claims 25.0°C, but actual range is 8.3°C to 8.5°C"
```

### **Test 4: Distance Unit Validation**
```python
# PASS Example:
llm_response = "floats positioned at 12.1 degrees distance"
✅ PASS: Correctly identifies distance_approx as degrees

# FAIL Example:
llm_response = "floats within 12.1 kilometers"
❌ FAIL: "Claims 'kilometers' but distance_approx values are in degrees"
```

## 4. **JSON Structure Explanation**

Here's what each field in the JSON results means:

```json
{
  "query": "floats near india",
  "passed": true,  // ✅ No errors found = PASSED
  "errors": [],    // ❌ List of accuracy violations
  "warnings": [    // ⚠️ Suspicious but not error-level issues
    "Suspicious large number: 345,898,635,266,192 - verify this is accurate"
  ],
  "database_facts": {  // 🏛️ GROUND TRUTH from actual database
    "result_count": 7,
    "float_ids": ["2902191", "2902192", ...],
    "temperatures": [8.345, 8.322, ...],
    "unique_floats": 7
  },
  "llm_claims": {      // 🤖 What the LLM actually claimed
    "float_count_claims": [7.0],
    "temperature_claims": [8.34],
    "fabricated_numbers": [345898635266192]
  },
  "fix_suggestions": [ // 💡 How to fix the issues
    "System appears to be working correctly"
  ]
}
```

## 5. **Pass/Fail Logic**

A test **PASSES** when:
- ✅ LLM float count exactly matches database count
- ✅ All temperatures are within realistic ranges (-5°C to 35°C)
- ✅ All salinities are within realistic ranges (30-40 PSU)
- ✅ No numbers exceed 10 million (fabrication threshold)
- ✅ Distance units are correctly identified as degrees

A test **FAILS** when:
- ❌ LLM reports wrong float count (3 floats when database has 7)
- ❌ LLM generates massive fake numbers (345,898,635,266,192)
- ❌ LLM claims unrealistic temperatures (1000°C)
- ❌ LLM converts degrees to kilometers incorrectly

## 6. **Real Examples from JSON**

### ✅ **PASSING Example:**
```json
{
  "query": "floats near india",
  "passed": true,
  "errors": [],
  "database_facts": {"result_count": 7},
  "llm_claims": {"float_count_claims": [7.0]}
}
```
**Explanation:** LLM correctly reported 7 floats when database had 7.

### ❌ **FAILING Example:**
```json
{
  "query": "show floats within 50km", 
  "passed": false,
  "errors": ["Float count error: Claims 1.0 floats, actual database returned 17 floats"],
  "database_facts": {"result_count": 17},
  "llm_claims": {"float_count_claims": [1.0, 2.0, 3.0]}
}
```
**Explanation:** LLM claimed 1-3 floats when database actually had 17 floats.

## 7. **How to Read Your Results**

When you run the test and get JSON results:

1. **Check "success_rate"** - Overall percentage of passed tests
2. **Look at "errors"** - Specific problems found in each query
3. **Compare "database_facts" vs "llm_claims"** - See exact discrepancies
4. **Read "fix_suggestions"** - Get actionable improvement recommendations

## 8. **Why This Verification is Reliable**

This verification system is trustworthy because:

1. **Ground Truth**: Uses actual database queries, not assumptions
2. **Comprehensive**: Tests multiple aspects (counts, ranges, fabrication)
3. **Specific**: Points to exact numbers that are wrong
4. **Actionable**: Provides specific fixes for each issue
5. **Automated**: No human bias in the verification process

The JSON results give you complete transparency into exactly what the LLM said versus what the database actually contains, making it easy to identify and fix accuracy issues.

---

**To run verification on your system:**
```bash
python test_llm_accuracy_comprehensive.py  # Generates JSON results
python analyze_verification_simple.py      # Analyzes the JSON
```