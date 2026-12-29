## 缺陷分類 － 對應評分：defect_taxonomy
（把找到的問題歸成類別，不是只逐條列出；每一類都要說明為什麼該退件。）

| 你發現的問題 | 屬於哪一類 | 出現在哪裡（檔案／行為） | 為什麼這一類問題該讓專案被退件 |
|---|---|---|---|
| 資料路徑寫死為 C:/Users/pm/Desktop/credit-dirty_v2.csv | 結果能不能重現（可攜性） | credit_pipeline_v2.py 第 18 行 DATA_PATH、第 20 行 read_csv | 路徑只存在原作者電腦，別人讀不到檔案，程式無法在其他環境重新執行，結果無法驗證 |
| train_test_split 與 RandomForestClassifier 都沒設 random_state | 結果能不能重現（可重現性） | 第 43-45 行 train_test_split、第 47 行 RandomForestClassifier | 每次切分與模型結果都可能不同，無法重現同一個結果，也無法公平比較不同版本 |
| 環境只寫 pip install pandas scikit-learn，沒記錄套件版本 | 結果能不能重現（環境交代） | 檔頭環境需求註解 | 套件版本不同行為可能不同，別人無法重建相同執行環境 |
| 特徵包含 LEAK_FUTURE_DEFAULT，帶有未來資訊 | 模型評估可不可信（資料洩漏） | 第 32-33 行 feature_cols | 預測當下拿不到的資訊被放進模型，等於先看答案，準確率再高也不代表真的會預測 |
| 先對全部資料 fit_transform 標準化，才切分訓練/測試集 | 模型評估可不可信（前處理順序） | 第 41 行 fit_transform、第 43 行 train_test_split | 測試集資訊提前參與標準化參數計算，測試集不再獨立，評估結果會偏樂觀 |
| 只印測試集準確率就下結論說模型可以上線 | 模型評估可不可信（指標不足） | 第 52、54 行 accuracy 與註解 | 違約資料通常類別不平衡，只看 accuracy 看不出漏抓違約的代價，無法判斷模型是否值得上線 |
| drop_duplicates 與刪除 ID 空字串後只印「資料清理完成」，沒記錄刪了幾筆 | 資料處理能不能追查 | 第 27-29 行清理程式 | 每一步刪了多少資料無法追查，事後無法稽核資料損失是否合理 |
| BILL_AMT1 缺值直接補 0 當作沒欠款，沒說明依據與影響筆數 | 資料處理能不能追查 | 第 24 行 fillna(0) | 把未知金額當成沒欠款會扭曲特徵意義，且沒記錄影響範圍，結論無法追查 |
| train_test_split 沒設定 stratify=y | 模型評估可不可信（切分設計） | credit_pipeline_v2.py 第 43-45 行 train_test_split | 分類任務不保持類別比例，訓練與測試分布可能不一致，評估結果不可靠 |
