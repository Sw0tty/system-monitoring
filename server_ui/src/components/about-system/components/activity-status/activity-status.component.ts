import { Component, input } from "@angular/core";


@Component({
    selector: 'activity-status',
    templateUrl: './activity-status.component.html',
    styleUrl: './activity-status.component.scss',
})
export class ActivityStatusComponent {
    public isActive = input.required<boolean>();
}
