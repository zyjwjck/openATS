<template>
  <div v-if="haibaos.length" class="haibao-carousel">
    <div class="haibao-stage" :style="{ height: height + 'px' }">
      <template v-for="(hb, i) in haibaos" :key="hb.id || i">
        <a
          v-if="hb.link"
          class="haibao-slide"
          :class="{ 'is-active': i === activeIndex }"
          :href="hb.link"
          target="_blank"
          rel="noopener noreferrer"
        >
          <img :src="imgUrl(hb.image)" :alt="`海报${i + 1}`" />
        </a>
        <div v-else class="haibao-slide" :class="{ 'is-active': i === activeIndex }">
          <img :src="imgUrl(hb.image)" :alt="`海报${i + 1}`" />
        </div>
      </template>
    </div>
    <div v-if="haibaos.length > 1" class="haibao-dots">
      <span
        v-for="(hb, i) in haibaos"
        :key="'dot-' + (hb.id || i)"
        class="haibao-dot"
        :class="{ 'is-active': i === activeIndex }"
        @click="activeIndex = i"
      ></span>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { BASE_URL } from '/@/store/constants'
import { listApi as listHaibaos } from '/@/api/index/haibao'

const props = defineProps({
  position: { type: String, default: '全部' },
  height: { type: Number, default: 300 },
})

const haibaos = ref([])
const activeIndex = ref(0)
let timer = null

const imgUrl = (path) => {
  if (!path) return ''
  if (/^https?:\/\//.test(path)) return path
  return BASE_URL + (path.startsWith('/') ? path : '/upload/' + path)
}

const loadHaibaos = () => {
  if (timer) {
    clearInterval(timer)
    timer = null
  }
  activeIndex.value = 0
  listHaibaos({ position: props.position }).then(res => {
    const list = Array.isArray(res?.data) ? res.data : []
    haibaos.value = list.filter(item => item.image)
    if (haibaos.value.length > 1) {
      timer = setInterval(() => {
        activeIndex.value = (activeIndex.value + 1) % haibaos.value.length
      }, 5000)
    }
  }).catch(() => { haibaos.value = [] })
}

onMounted(loadHaibaos)
watch(() => props.position, loadHaibaos)
onUnmounted(() => { if (timer) clearInterval(timer) })
</script>

<style scoped lang="less">
.haibao-carousel {
  width: 100%;
  max-width: 1100px;
  margin: 0 auto;
}

.haibao-stage {
  position: relative;
  width: 100%;
  overflow: hidden;
  border-radius: 10px;
  background: #eef2f7;
  box-shadow: 0 4px 18px rgba(31, 56, 88, 0.08);
}

.haibao-slide {
  position: absolute;
  inset: 0;
  display: block;
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.6s ease;

  &.is-active {
    opacity: 1;
    pointer-events: auto;
  }

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }
}

.haibao-dots {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 8px;
  margin-top: 12px;
}

.haibao-dot {
  width: 8px;
  height: 8px;
  border-radius: 4px;
  background: rgba(21, 40, 68, 0.2);
  cursor: pointer;
  transition: all 0.3s ease;

  &.is-active {
    width: 22px;
    background: #4684e2;
  }
}

@media (max-width: 768px) {
  .haibao-stage {
    border-radius: 6px;
  }
}
</style>
