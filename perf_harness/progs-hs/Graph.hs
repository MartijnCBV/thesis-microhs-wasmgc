module Graph where

data Peano = Zero | Succ Peano
    deriving ()

one :: Peano
one = Succ Zero
two :: Peano
two = Succ one
three :: Peano
three = Succ two
add :: Peano -> Peano -> Peano
add Zero     y = y
add (Succ x) y = Succ (add x y)
mul :: Peano -> Peano -> Peano
mul Zero     _ = Zero
mul (Succ x) y = add y (mul x y)
fac :: Peano -> Peano
fac Zero     = Succ Zero
fac (Succ x) = mul (Succ x) (fac x)
eqnat :: Peano -> Peano -> Bool
eqnat Zero     Zero     = True
eqnat Zero     (Succ _) = False
eqnat (Succ _) Zero     = False
eqnat (Succ x) (Succ y) = eqnat x y
sumto :: Peano -> Peano
sumto Zero     = Zero
sumto (Succ x) = add (Succ x) (sumto x)
n5 :: Peano
n5 = add two three
n6 :: Peano
n6 = add three three
n8 = add n5 three
n17 :: Peano
n17 = add n6 (add n6 n5)
n37 :: Peano
n37 = Succ (mul n6 n6)
n54 :: Peano
n54 = add n17 n37
n56 :: Peano
n56 = add n54 two
n703 :: Peano
n703 = sumto n37
n720 :: Peano
n720 = fac n6
n40320 :: Peano
n40320 = fac n8

boolToInt :: Bool -> Int
boolToInt False = 0
boolToInt True  = 1

main = boolToInt (eqnat (mul n8 n40320) (mul n8 (mul n720 n56)))
-- main = boolToInt (eqnat (fac (add n8 one)) (fac (add n8 one)))