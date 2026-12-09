<script setup lang="ts">
function greet() {
  return t('greeting')
}
</script>

<template>
  <section>
    <span :title="t('title')">{{ $t('welcome') }}</span>
  </section>
</template>

<style>
.greeting {
  color: red;
}
</style>
