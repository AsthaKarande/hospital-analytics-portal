import pickle

# # View MODEL INFO (accuracy, AUC, features etc.)
# with open("model/model_info.pkl", "rb") as f:
#     info = pickle.load(f)

# for key, value in info.items():
#     print(f"{key}: {value}")
    
    
    
    
# View ENCODERS (what categories exist)
with open("model/encoders.pkl", "rb") as f:
    encoders = pickle.load(f)

for name, encoder in encoders.items():
    print(f"{name}: {list(encoder.classes_)}")