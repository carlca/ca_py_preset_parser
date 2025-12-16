class ReadResult:
   def __init__(self, pos: int, size: int, data: bytes):
      self.pos = pos
      self.size = size
      self.data = data

   def __bool__(self):
      return self.size > 0

   def __str__(self):
      data_str = " ".join(f"{b}" for b in self.data)
      return f"pos: {self.pos}, size: {self.size}, data: [{data_str}]"


class PresetParser:
   def __init__(self):
      self.debug = False

   def process_preset(self, file_name: str):
      pos = 0x36

      with open(file_name, "rb") as f:
         while True:
            result = self.read_key_and_value(f, pos)
            pos = result.pos
            if result.size == 0:
               break
      print()

   def read_key_and_value(self, f, pos: int) -> ReadResult:
      skips = self.get_skip_size(f, pos)
      if self.debug:
         self.get_skip_size_debug(f, pos)
         print(f"{skips} skips")
      pos += skips

      result = self.read_next_size_and_chunk(f, pos)
      pos = result.pos
      _ = result.size
      print(f"[{self.vec_to_string(result.data)}] ", end="")

      skips = self.get_skip_size(f, pos)
      if self.debug:
         self.get_skip_size_debug(f, pos)
         print(f"{skips} skips")
      pos += skips

      result = self.read_next_size_and_chunk(f, pos)
      print(self.vec_to_string(result.data))

      return ReadResult(result.pos, result.size, bytes())

   def get_skip_size(self, f, pos: int) -> int:
      result = self.read_from_file(f, pos, 32, True)
      for i in range(len(result.data)):
         if result.data[i] >= 0x20 and (i == 5 or i == 8 or i == 13):
            return i - 4
      return 1

   def get_skip_size_debug(self, f, pos: int):
      result = self.read_from_file(f, pos, 32, True)
      print("")
      for b in range(len(result.data)):
         print(f"{result.data[b]:02x} ", end="")
      print()
      for b in range(len(result.data)):
         if result.data[b] >= 0x31:
            print(f"{chr(result.data[b])} ", end="")
         else:
            print("   ", end="")
      print()

   def read_next_size_and_chunk(self, f, pos: int) -> ReadResult:
      int_chunk = self.read_int_chunk(f, pos)
      if not int_chunk:
         return ReadResult(pos, 0, bytes())
      return self.read_from_file(f, int_chunk.pos, int_chunk.size, True)

   def read_int_chunk(self, f, pos: int) -> ReadResult:
      new_read = self.read_from_file(f, pos, 4, True)
      if not new_read.data:
         return ReadResult(0, 0, bytes())
      pos = new_read.pos
      size = 0
      for i in range(4):
         size |= new_read.data[i] << ((3 - i) * 8)
      return ReadResult(pos, int(size), bytes())

   @staticmethod
   def print_byte_vector(data: bytes):
      for i in range(len(data)):
         print(f"{data[i]:02x} ", end="")
      print()

   @staticmethod
   def read_from_file(f, pos: int, size: int, advance: bool) -> ReadResult:
      try:
         f.seek(pos)
      except:
         return ReadResult(0, 0, bytes())
      data = f.read(size)
      return ReadResult(pos + size if advance else 0, size, data)

   @staticmethod
   def vec_to_string(data: bytes) -> str:
      result = ""
      for i in range(len(data)):
         if data[i] == 0x00:
            break
         result += chr(data[i])
      return result
