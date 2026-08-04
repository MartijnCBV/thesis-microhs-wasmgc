module GC where

-- data Tree = Node Tree Tree
--           | Leaf Int

-- build :: Int -> Int -> Tree
-- build 0 n = Leaf n
-- build d n = Node (build (d-1) n)
--                  (build (d-1) n)

-- -- to assure the tree is evaluated
-- eval :: Tree -> Int
-- eval (Leaf n)   = n
-- eval (Node l r) = eval l + eval r

-- loop :: Int -> Int -> Int
-- loop 0 acc = acc
-- loop n acc = let tree = build 5 n
--              in  loop (n-1) (acc + eval tree)

-- main :: Int
-- main = loop 10 0

data Box = Box Int | End

dump :: Box -> Box
dump _ = End

loop :: Int -> Int
loop 0 = 0
loop n = case dump (Box 42) of
  End -> loop (n-1)

main :: Int
main = loop 400000