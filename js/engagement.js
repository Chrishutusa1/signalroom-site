/* Engagement click events for GA4 (G-RZNHLJSRW3 is loaded and hostname-gated in each page).
   Sends one event per click on the links that lead somewhere that matters:
   screen_test_click  - a Your Screen Test sign-up button (Microsoft Forms link) - key event
   screen_test_view   - any link to the /your-screen-test page
   hdsc_click         - any link to hutchinsdatastrategy.com - key event
   sponsor_click      - any link to the /sponsor page
   related_episode_click / youtube_subscribe_click - the episode "Keep listening" block */
(function () {
  'use strict';
  function send(name, params) {
    if (typeof window.gtag === 'function') {
      params.transport_type = 'beacon';
      params.page_path = location.pathname;
      window.gtag('event', name, params);
    }
  }
  document.addEventListener('click', function (event) {
    var link = event.target.closest ? event.target.closest('a[href]') : null;
    if (!link) return;
    var href = link.href || '';
    var engage = link.getAttribute('data-engage') || '';
    var text = (link.textContent || '').trim().slice(0, 100);
    if (href.indexOf('forms.cloud.microsoft') !== -1 && location.pathname.indexOf('/your-screen-test') === 0) {
      send('screen_test_click', { link_text: text, lead_type: 'screen_test' });
    } else if (/\/your-screen-test(\/|$|\?|#)/.test(href)) {
      send('screen_test_view', { link_text: text, placement: engage || 'link' });
    } else if (href.indexOf('hutchinsdatastrategy.com') !== -1) {
      send('hdsc_click', { link_text: text, link_url: href, placement: engage || 'link' });
    } else if (/\/sponsor(\/|$|\?|#)/.test(href)) {
      send('sponsor_click', { link_text: text, placement: engage || 'link' });
    } else if (engage === 'related-episode') {
      send('related_episode_click', { link_url: href });
    } else if (engage === 'youtube-subscribe') {
      send('youtube_subscribe_click', {});
    }
  }, true);
})();
