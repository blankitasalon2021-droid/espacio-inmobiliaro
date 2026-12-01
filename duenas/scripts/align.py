# Aligns an AI-staged image to the original frame (ORB features + homography on structure, RANSAC).
import cv2, numpy as np, sys
src, ai, out = sys.argv[1:4]
A = cv2.imread(src); B = cv2.imread(ai)
B = cv2.resize(B, (A.shape[1], int(B.shape[0] * A.shape[1] / B.shape[1])), interpolation=cv2.INTER_AREA)
ga, gb = cv2.cvtColor(A, cv2.COLOR_BGR2GRAY), cv2.cvtColor(B, cv2.COLOR_BGR2GRAY)
orb = cv2.ORB_create(8000)
ka, da = orb.detectAndCompute(ga, None); kb, db = orb.detectAndCompute(gb, None)
m = cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(db, da, k=2)
good = [x for x, y in m if x.distance < 0.75 * y.distance]
pb = np.float32([kb[x.queryIdx].pt for x in good]); pa = np.float32([ka[x.trainIdx].pt for x in good])
Hm, inl = cv2.findHomography(pb, pa, cv2.RANSAC, 4.0)
print('matches', len(good), 'inliers', int(inl.sum()))
W = cv2.warpPerspective(B, Hm, (A.shape[1], A.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
cv2.imwrite(out, W)
