module BinCoef where

choose :: Int -> Int -> Int
choose n 0 = 1
choose n k
    | k == n    = 1
    | otherwise = choose (n - 1) (k - 1) + choose (n - 1) k

main = choose 20 10