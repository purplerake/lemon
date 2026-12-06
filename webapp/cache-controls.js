import { createElement as h } from 'react';

function Action({ name, label, busy, className }) {
    return h('form', { action: '{{ control_url }}', method: 'post', 'data-loading-form': '', 'data-view': `react-${name}` },
        h('button', { type: 'submit', className, 'data-loading-label': busy },
            name === 'update' && h('span', { 'aria-hidden': true }, '↻ '), label));
}

export const Refresh = () => h(Action, { name: 'update', label: 'Update', busy: 'Updating…', className: 'button button-primary' });
export const Reset = () => h(Action, { name: 'reset', label: 'Reset cached history', busy: 'Resetting…', className: 'reset-history' });
