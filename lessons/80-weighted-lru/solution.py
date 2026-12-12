class Cache:
    def __init__(self,capacity):
        from collections import OrderedDict
        if type(capacity) is not int or capacity<1:raise ValueError("invalid capacity")
        self.capacity=capacity;self.size=0;self.data=OrderedDict()
    def get(self,key):
        if key not in self.data:return None
        self.data.move_to_end(key);return self.data[key]
    def put(self,key,value):
        if type(value) is not bytes:raise ValueError("bytes required")
        if len(value)>self.capacity:return False
        if key in self.data:self.size-=len(self.data.pop(key))
        while self.size+len(value)>self.capacity:
            _,old=self.data.popitem(last=False);self.size-=len(old)
        self.data[key]=value;self.size+=len(value);return True
