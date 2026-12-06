nums = [7, 6, 8, 7,7,7,5,7]
val = 7

j = 0

for i in range(len(nums)):
    if nums[i] != val:
        nums[j] = nums[i]
        j += 1
print(nums[:j])