# Integration Testing Guide

## ✅ Service Status Checklist

Before testing, ensure all services are running:

### 1. PostgreSQL Database
```bash
# Check if PostgreSQL is running
sudo systemctl status postgresql
# Should be running on port 5432
```

### 2. Python AI Engine (Port 5000) ✅ RUNNING
```bash
# Current status: RUNNING (PID: 35740)
# Logs: tail -f /tmp/ai-engine.log

# To stop: kill $(ps aux | grep 'python3 main.py' | grep -v grep | awk '{print $2}')
# To start:
cd /home/ainosoft/NIraj-workspace/SelAiPython/ai-engine
python3 main.py > /tmp/ai-engine.log 2>&1 &
```

### 3. Orchestration Service (Port 8082)
```bash
# Start from your Java project
./mvnw spring-boot:run -pl orchestration-service
```

### 4. Execution Service (Port 8083)
```bash
# Start from your Java project  
./mvnw spring-boot:run -pl execution-service
```

---

## 🧪 Test the Full Loop

### Option 1: Test Python AI Engine Directly

#### Using Postman:

**Request Setup:**
- **Method**: `POST`
- **URL**: `http://localhost:5000/api/generate-tests`
- **Headers**:
  - `Content-Type`: `application/json`
- **Body** (raw JSON):
```json
{
  "url": "https://www.google.com",
  "context": {
    "browser": "chrome",
    "testType": "smoke"
  }
}
```

#### Using cURL:
```bash
curl -X POST http://localhost:5000/api/generate-tests \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.google.com",
    "context": {
      "browser": "chrome",
      "testType": "smoke"
    }
  }'
```

**Expected Response:**
```json
{
  "tests": [
    {
      "name": "AI Generated Smoke Test",
      "description": "Basic interaction check for https://www.google.com",
      "steps": [
        {
          "action": "open_url",
          "selector": null,
          "value": null,
          "url": "https://www.google.com",
          "expectedText": null
        },
        {
          "action": "type",
          "selector": "input[name='q']",
          "value": "Selenium Testing",
          "url": null,
          "expectedText": null
        },
        {
          "action": "click",
          "selector": "input[name='btnK']",
          "value": null,
          "url": null,
          "expectedText": null
        },
        {
          "action": "assert_text",
          "selector": "body",
          "value": null,
          "url": null,
          "expectedText": "Selenium"
        }
      ]
    }
  ]
}
```

### Option 2: Test Full Java → Python → Selenium Flow

#### Using Postman:

**Request Setup:**
- **Method**: `POST`
- **URL**: `http://localhost:8082/api/test-runs`
- **Headers**:
  - `Content-Type`: `application/json`
- **Body** (raw JSON):
```json
{
  "projectId": 1,
  "url": "https://www.google.com",
  "browser": "chrome",
  "testType": "smoke"
}
```

#### Using cURL:
```bash
curl -X POST http://localhost:8082/api/test-runs \
  -H "Content-Type: application/json" \
  -d '{
    "projectId": 1,
    "url": "https://www.google.com",
    "browser": "chrome",
    "testType": "smoke"
  }'
```

---

## 📊 What to Watch For

### Orchestration Service Console
Look for these log messages:
- ✅ `Calling AI Engine...`
- ✅ `AI Engine returned 1 test cases`
- ✅ `Sending test execution request...`

### Python AI Engine Console
```bash
tail -f /tmp/ai-engine.log
```
Look for:
- ✅ `Received analysis request for: https://www.google.com`
- ✅ `POST /api/generate-tests HTTP/1.1" 200 OK`

### Execution Service Console
Look for:
- ✅ `Executing step: open_url`
- ✅ `Executing step: type`
- ✅ `Executing step: click`
- ✅ `Executing step: assert_text`

### Browser Behavior
- ✅ Chrome window opens automatically
- ✅ Navigates to Google.com
- ✅ Types "Selenium Testing" in search box
- ✅ Clicks search button
- ✅ Verifies "Selenium" text appears
- ✅ Browser closes

---

## 🐛 Troubleshooting

### Python Service Won't Start
```bash
# Check if port 5000 is already in use
sudo lsof -i :5000

# Kill existing process if needed
kill $(lsof -t -i:5000)
```

### Can't Connect to Python from Java
#### Using Postman:
**Health Check:**
- **Method**: `GET`
- **URL**: `http://localhost:5000/docs`
- Should display FastAPI Swagger UI in browser

#### Using Browser:
```bash
# Open in browser to see API documentation
http://localhost:5000/docs
```

### Java Services Can't Find Database
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Check database exists
psql -U postgres -c "\l" | grep test_automation
```

---

## 🎯 Success Criteria

The integration is successful when:

1. ✅ Python AI Engine responds to health check
2. ✅ Java Orchestrator can call Python endpoint
3. ✅ Python returns valid JSON matching Java DTOs
4. ✅ Java Execution Service receives test steps
5. ✅ Selenium opens browser and executes test
6. ✅ Test results are saved to database

---

## 📝 Current Status

✅ **Python AI Engine**: Running on port 5000  
⏳ **Orchestration Service**: Need to start (port 8082)  
⏳ **Execution Service**: Need to start (port 8083)  
⏳ **PostgreSQL**: Need to verify (port 5432)

**Next Step**: Start the Java services and run the full integration test!
