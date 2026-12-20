# CubeIDE'siz derleme + yükleme (Mac / Linux / Windows-MSYS).
#   make KART=s1          -> derle/build/s1.bin  (NUCLEO-G071RB, adres 1)
#   make KART=s2          -> NUCLEO-F401RE, adres 2
#   make KART=s3          -> NUCLEO-L152RE, adres 3
#   make hepsi            -> üçünü derle
#   make KART=s2 yukle    -> st-flash ile karta yaz (kart mini-USB ile takılı)
# ST paketleri: ./paketleri_indir.sh  (varsayılan yer ~/stm32-paketler)

PAKET ?= $(HOME)/stm32-paketler
KART  ?= s1

ifeq ($(KART),s1)
  AILE := g0
  CPU  := -mcpu=cortex-m0plus
  DEF  := -DSTM32G071xx
  STARTUP := $(PAKET)/cmsis_device_g0/Source/Templates/gcc/startup_stm32g071xx.s
  LD   := bellek_s1_g071rb.ld
  UYG  := ../s1_sicaklik/uygulama_s1_sicaklik.c
  HALX := uart_ex
else ifeq ($(KART),s2)
  AILE := f4
  CPU  := -mcpu=cortex-m4 -mfpu=fpv4-sp-d16 -mfloat-abi=hard
  DEF  := -DSTM32F401xE
  STARTUP := $(PAKET)/cmsis_device_f4/Source/Templates/gcc/startup_stm32f401xe.s
  LD   := bellek_s2_f401re.ld
  UYG  := ../s2_pompa/uygulama_s2_pompa.c
  HALX := flash_ex
else ifeq ($(KART),s3)
  AILE := l1
  CPU  := -mcpu=cortex-m3
  DEF  := -DSTM32L152xE
  STARTUP := $(PAKET)/cmsis_device_l1/Source/Templates/gcc/startup_stm32l152xe.s
  LD   := bellek_s3_l152re.ld
  UYG  := ../s3_tank/uygulama_s3_tank.c
  HALX := flash_ex
else
  $(error KART s1, s2 ya da s3 olmali)
endif

HALD := $(PAKET)/stm32$(AILE)xx_hal_driver
DEVD := $(PAKET)/cmsis_device_$(AILE)
B    := build/$(KART)
# Harici pull-up sürümü: make KART=s1 EK=-DRX_HARICI_PULLUP B=build/s1_harici
EK   ?=

HAL_MOD := hal hal_cortex hal_rcc hal_rcc_ex hal_gpio hal_uart hal_dma \
           hal_pwr hal_pwr_ex hal_flash hal_$(HALX)
HAL_SRC := $(foreach m,$(HAL_MOD),$(HALD)/Src/stm32$(AILE)xx_$(m).c)

SRC := main_kart.c libc_yok.c ../ortak/modbus_slave.c $(UYG) \
       $(DEVD)/Source/Templates/system_stm32$(AILE)xx.c $(HAL_SRC)

CC := arm-none-eabi-gcc
OC := arm-none-eabi-objcopy
SZ := arm-none-eabi-size

CFLAGS := $(CPU) -mthumb $(DEF) -DUSE_HAL_DRIVER -Os -g -std=gnu11 -ffreestanding \
          $(EK) -Wall -ffunction-sections -fdata-sections \
          -I. -I$(B) -I../ortak -I$(HALD)/Inc -I$(DEVD)/Include \
          -I$(PAKET)/cmsis_core/CMSIS/Core/Include
LDFLAGS := $(CPU) -mthumb -T$(LD) -Wl,--gc-sections -Wl,-Map=$(B)/$(KART).map \
           -nostdlib -lgcc

.PHONY: all hepsi yukle temiz
all: $(B)/$(KART).bin

# HAL ayar dosyası: ST'nin şablonu olduğu gibi kopyalanır.
$(B)/stm32$(AILE)xx_hal_conf.h: | $(B)
	cp $(HALD)/Inc/stm32$(AILE)xx_hal_conf_template.h $@

$(B):
	mkdir -p $@

$(B)/$(KART).elf: $(SRC) $(STARTUP) $(LD) bolumler.ld $(B)/stm32$(AILE)xx_hal_conf.h
	$(CC) $(CFLAGS) $(SRC) $(STARTUP) $(LDFLAGS) -o $@
	$(SZ) $@

$(B)/$(KART).bin: $(B)/$(KART).elf
	$(OC) -O binary $< $@
	@echo ">>> Hazir: $@"

hepsi:
	$(MAKE) KART=s1 && $(MAKE) KART=s2 && $(MAKE) KART=s3

yukle: $(B)/$(KART).bin
	st-flash --reset write $< 0x08000000

temiz:
	rm -rf build
