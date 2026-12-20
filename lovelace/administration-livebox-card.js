class AdministrationLiveboxCard extends HTMLElement {
 constructor(){super();this.attachShadow({mode:"open"});}
 setConfig(config){this.config=config;this.mount();}
 set hass(hass){this._hass=hass;if(this.panel)this.panel.hass=hass;else this.mount();}
 async mount(){if(this.loading||this.panel||!this.config||!this._hass)return;this.loading=true;try{
  if(!customElements.get("livebox-admin-panel"))await import(new URL("/livebox-admin-assets/panel.js?v=9",window.location.origin).href);
  const p=document.createElement("livebox-admin-panel");p.panel={config:this._hass.panels?.["livebox-admin"]?.config||this.config.panel_config};p.hass=this._hass;this.panel=p;
  const style=document.createElement("style");style.textContent=":host{display:block}";
  this.shadowRoot.replaceChildren(style,p);
 }catch(e){const a=document.createElement("a");a.href="/livebox-admin";a.textContent="Ouvrir les réglages Livebox";this.shadowRoot.replaceChildren(a);}finally{this.loading=false;}}
 getCardSize(){return 10;}
}
customElements.define("administration-livebox-card-v2",AdministrationLiveboxCard);
