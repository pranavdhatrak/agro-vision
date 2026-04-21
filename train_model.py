import torch 
import torch.nn as nn
import torch.optim as optim
from torchvision import datasets, transforms, models
from torch.utils.data import DataLoader
import os

device=torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("Usind device:", device)


transform=transforms.Compose([
    transforms.Resize((128, 128)),
    transforms.ToTensor(),
])

dataset=datasets.ImageFolder("dataset", transform=transform)

num_classes = len(dataset.classes)
print("number of classes:",num_classes)

subset_size = 1500
dataset= torch.utils.data.Subset(dataset, range(min(len(dataset), subset_size)))

train_loader = DataLoader(dataset, batch_size=32, shuffle=True)

model = models.mobilenet_v2(weights="DEFAULT")

model.classifier[1] = nn.Linear(model.last_channel, num_classes)
model = model.to(device)

criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=0.001)

epochs =3
for epoch in range(epochs):
    running_loss=0.0
    for images, labels in train_loader:
        images, labels = images.to(device), labels.to(device)

        optimizer.zero_grad()
        outputs =model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()

        running_loss += loss.item()
    
    print(f"Epoch [{epoch+1}/{epochs}] Loss: {running_loss:.4f}")

torch.save({
    'model_state_dict':model.state_dict(),
    'classes':dataset.dataset.classes
},"plant_disease_model.pth")

print("Training complete. Model saved.")
